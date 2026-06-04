"""
Translation Agent - LexBridge AI

法律翻译 Agent 核心流程:
  文档上传 → OCR解析 → 文本切分 → 术语匹配 → 大模型翻译 → 格式恢复 → 翻译结果

支持的文档格式: DOCX, PDF, TXT
"""
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum
import re


class TranslationStage(Enum):
    UPLOAD = "upload"
    OCR = "ocr"
    SEGMENT = "segment"
    TERM_MATCH = "term_match"
    TRANSLATE = "translate"
    FORMAT_RESTORE = "format_restore"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass
class TranslationContext:
    """翻译上下文"""
    task_id: str
    source_lang: str
    target_lang: str
    source_text: str = ""
    segments: List["Segment"] = field(default_factory=list)
    term_matches: Dict[str, str] = field(default_factory=dict)
    translation_memory_hits: List[dict] = field(default_factory=list)
    options: dict = field(default_factory=dict)


@dataclass
class Segment:
    """文本片段"""
    index: int
    source_text: str
    translated_text: Optional[str] = None
    confidence_score: float = 0.0
    term_matches: List[dict] = field(default_factory=list)
    status: str = "pending"
    source_font_info: Optional[dict] = None  # Word 字体/样式信息


class TranslationAgent:
    """
    法律翻译 Agent
    
    处理流程:
    1. 文档解析 - 根据格式提取文本内容
    2. 文本切分 - 按句子/段落智能切分
    3. 术语匹配 - 使用术语库标注法律术语
    4. 大模型翻译 - 调用 LLM 翻译，融入术语约束
    5. 格式恢复 - 恢复原文档格式
    """

    def __init__(self, llm_client=None, milvus_client=None):
        self.llm_client = llm_client
        self.milvus_client = milvus_client
        self.current_stage = TranslationStage.UPLOAD

    async def process_document(
        self, file_content: bytes, file_format: str,
        source_lang: str, target_lang: str,
        terminology_base_id: Optional[str] = None,
        use_tm: bool = True
    ) -> TranslationContext:
        """
        处理翻译文档的完整流程
        """
        context = TranslationContext(
            task_id="",
            source_lang=source_lang,
            target_lang=target_lang
        )

        # Stage 1: OCR/文本提取
        self.current_stage = TranslationStage.OCR
        text, format_info = await self._extract_text(file_content, file_format)
        context.source_text = text

        # Stage 2: 文本切分
        self.current_stage = TranslationStage.SEGMENT
        context.segments = self._segment_text(text, format_info)

        # Stage 3: 术语匹配
        self.current_stage = TranslationStage.TERM_MATCH
        if terminology_base_id:
            context.term_matches = await self._match_terminology(
                context.segments, terminology_base_id
            )

        # Stage 4: 大模型翻译
        self.current_stage = TranslationStage.TRANSLATE
        # Translation memory lookup
        if use_tm:
            context.translation_memory_hits = await self._search_tm(context.segments)

        # Execute translation for each segment
        await self._translate_segments(context)

        return context

    async def _extract_text(self, content: bytes, fmt: str) -> tuple[str, Optional[dict]]:
        """根据文件格式提取文本"""
        if fmt == "docx":
            return await self._extract_docx(content)
        elif fmt == "pdf":
            return await self._extract_pdf(content)
        elif fmt == "txt":
            return content.decode("utf-8"), None
        raise ValueError(f"Unsupported format: {fmt}")

    async def _extract_docx(self, content: bytes) -> tuple[str, dict]:
        """提取 DOCX 文本及格式信息"""
        try:
            from docx import Document
            from io import BytesIO
            doc = Document(BytesIO(content))
            paragraphs = []
            format_info = {"fonts": [], "styles": []}
            for i, para in enumerate(doc.paragraphs):
                if para.text.strip():
                    paragraphs.append(para.text)
                    # 记录格式信息用于格式恢复
                    for run in para.runs:
                        if run.font.name:
                            format_info["fonts"].append({
                                "segment": i,
                                "font": run.font.name,
                                "size": run.font.size,
                                "bold": run.font.bold,
                                "italic": run.font.italic
                            })
            return "\n\n".join(paragraphs), format_info
        except ImportError:
            # Fallback: treat as plain text
            return content.decode("utf-8", errors="ignore"), None

    async def _extract_pdf(self, content: bytes) -> tuple[str, Optional[dict]]:
        """提取 PDF 文本"""
        try:
            from PyPDF2 import PdfReader
            from io import BytesIO
            reader = PdfReader(BytesIO(content))
            text_parts = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
            return "\n\n".join(text_parts), None
        except ImportError:
            return content.decode("utf-8", errors="ignore"), None

    def _segment_text(self, text: str, format_info: Optional[dict] = None) -> List[Segment]:
        """
        智能文本切分
        法律文本切分规则:
        1. 按双换行分段
        2. 按法律条款编号分句 (第一条, Article 1, 1., (1) 等)
        3. 按句末标点分句
        """
        segments = []
        # 法律条款模式
        article_pattern = re.compile(
            r'(第[一二三四五六七八九十百千万\d]+条|Article\s+\d+|Section\s+\d+|'
            r'^\d+\.\s|^\(\d+\)|^[A-E]\.\s)',
            re.MULTILINE
        )
        # 句末标点
        sentence_end = re.compile(r'[。！？；.!?;]\s*')

        # 先按段落切分
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

        index = 0
        for para in paragraphs:
            # 按法律条款编号进一步切分
            parts = article_pattern.split(para)
            if len(parts) > 1:
                for i, part in enumerate(parts):
                    if part.strip():
                        prefix = parts[i - 1] if i > 0 and article_pattern.match(parts[i - 1]) else ""
                        full_text = (prefix + part).strip()
                        segments.append(Segment(index=index, source_text=full_text))
                        index += 1
            else:
                # 按句末标点切分
                sentences = sentence_end.split(para)
                current = ""
                for sent in sentences:
                    current += sent
                    if len(current) > 30:  # 避免过短片段
                        segments.append(Segment(index=index, source_text=current.strip()))
                        index += 1
                        current = ""
                if current.strip():
                    segments.append(Segment(index=index, source_text=current.strip()))
                    index += 1

        return segments

    async def _match_terminology(
        self, segments: List[Segment], base_id: str
    ) -> Dict[str, str]:
        """
        术语匹配 - 标注法律术语
        在原文中匹配术语库条目，为翻译提供约束
        """
        term_matches = {}
        # 从 PostgreSQL 术语库加载术语
        for segment in segments:
            for term, translation in term_matches.items():
                if term in segment.source_text:
                    segment.term_matches.append({
                        "term": term,
                        "translation": translation,
                        "position": [
                            segment.source_text.index(term),
                            segment.source_text.index(term) + len(term)
                        ]
                    })
        return term_matches

    async def _search_tm(self, segments: List[Segment]) -> List[dict]:
        """
        翻译记忆库搜索
        使用 Milvus 向量检索相似翻译记忆
        """
        hits = []
        if self.milvus_client:
            for segment in segments:
                # 生成源文本向量并检索
                # embedding = await self._get_embedding(segment.source_text)
                # results = self.milvus_client.search(embedding, top_k=3)
                # hits.extend(results)
                pass
        return hits

    async def _translate_segments(self, context: TranslationContext):
        """
        使用大模型翻译每个片段
        """
        for segment in context.segments:
            try:
                translated = await self._call_llm_translate(
                    source_text=segment.source_text,
                    source_lang=context.source_lang,
                    target_lang=context.target_lang,
                    term_matches=segment.term_matches,
                    tm_hits=[
                        h for h in context.translation_memory_hits
                        if h.get("segment_index") == segment.index
                    ]
                )
                segment.translated_text = translated["text"]
                segment.confidence_score = translated.get("confidence", 0.95)
                segment.status = "translated"
            except Exception as e:
                segment.status = "error"
                segment.translated_text = f"[翻译失败: {str(e)}]"

    async def _call_llm_translate(
        self, source_text: str, source_lang: str, target_lang: str,
        term_matches: List[dict], tm_hits: List[dict]
    ) -> dict:
        """
        调用大模型翻译
        
        Prompt 设计要点:
        1. 法律文体风格约束
        2. 术语一致性要求
        3. 翻译记忆参考
        4. 数字/日期/金额精确翻译
        """
        system_prompt = """你是一位精通多语种法律文书翻译的专业译员。

翻译要求:
1. 严格保持原文的法律含义和效力
2. 使用目标语言的标准法律用语
3. 数字、金额、日期必须精确对应
4. 保持原文的条款结构
5. 使用正式、严谨的法律文书风格
6. 如遇到无法确定的术语，优先使用术语表提供的翻译"""

        term_constraints = ""
        if term_matches:
            term_constraints = "\n术语约束:\n" + "\n".join(
                f"- {t['term']} → {t['translation']}" for t in term_matches
            )

        tm_reference = ""
        if tm_hits:
            tm_reference = "\n翻译记忆参考:\n" + "\n".join(
                f"- {t.get('source', '')} → {t.get('target', '')}" for t in tm_hits[:3]
            )

        user_prompt = f"请将以下法律文本从{source_lang}翻译为{target_lang}:\n\n{source_text}{term_constraints}{tm_reference}"

        # In production, call actual LLM API
        if self.llm_client:
            # response = await self.llm_client.chat.completions.create(
            #     model="gpt-4o",
            #     messages=[
            #         {"role": "system", "content": system_prompt},
            #         {"role": "user", "content": user_prompt}
            #     ],
            #     temperature=0.1  # 法律翻译需要低温确保一致性
            # )
            # return {"text": response.choices[0].message.content, "confidence": 0.95}
            return {"text": f"[DEMO] {source_text[:50]}...", "confidence": 0.95}

        # Demo fallback
        return {"text": f"[LLM Translation] {source_text[:80]}...", "confidence": 0.92}

    def restore_format(self, context: TranslationContext, original_format: dict) -> str:
        """
        格式恢复 - 将翻译结果恢复为原文档格式
        """
        self.current_stage = TranslationStage.FORMAT_RESTORE
        # 在实际实现中，这里会将翻译后的文本填入原文档模板
        # 保持字体、样式、段落格式等
        result_parts = []
        for segment in context.segments:
            if segment.translated_text:
                result_parts.append(segment.translated_text)
        return "\n\n".join(result_parts)
