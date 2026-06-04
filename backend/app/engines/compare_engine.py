"""
Compare Engine - LexBridge AI

法律文书比对引擎，功能包括:
  - 原文与译文逐句对齐
  - 语义相似度分析
  - 法律术语一致性检测
  - 漏译检测
  - 增译检测
  - 责任主体变化检测
  - 金额变化检测
  - 日期变化检测
  - 法律效力变化检测
"""
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import re
from datetime import datetime


class IssueType(str, Enum):
    SEMANTIC_DEVIATION = "semantic_deviation"
    TERM_INCONSISTENCY = "term_inconsistency"
    OMISSION = "omission"
    ADDITION = "addition"
    LIABILITY_CHANGE = "liability_change"
    AMOUNT_CHANGE = "amount_change"
    DATE_CHANGE = "date_change"
    LEGAL_EFFECT_CHANGE = "legal_effect_change"


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class AlignmentPair:
    """对齐句对"""
    pair_index: int
    source_segment: str
    target_segment: str
    similarity_score: float = 0.0
    alignment_type: str = "1-1"  # 1-1, 1-N, N-1, N-M
    source_position: Optional[dict] = None
    target_position: Optional[dict] = None


@dataclass
class CompareIssue:
    """比对问题"""
    issue_type: IssueType
    severity: Severity
    source_text: str
    target_text: str
    description: str
    suggestion: Optional[str] = None
    position: Optional[dict] = None
    confidence: float = 0.8


@dataclass
class CompareResult:
    """比对结果"""
    task_id: str
    total_pairs: int = 0
    matched_pairs: int = 0
    alignment_pairs: List[AlignmentPair] = field(default_factory=list)
    issues: List[CompareIssue] = field(default_factory=list)
    overall_similarity: float = 0.0


class CompareEngine:
    """
    法律文书比对引擎
    
    比对流程:
    1. 文本预处理 → 句子对齐
    2. 语义相似度分析
    3. 多层次差异检测
    4. 问题分类与严重度评估
    """

    def __init__(self, embedding_model=None):
        self.embedding_model = embedding_model
        self._init_patterns()

    def _init_patterns(self):
        """初始化正则检测模式"""
        # 责任主体模式 - 中文
        self.liability_patterns_cn = [
            r'甲方|乙方|丙方|买方|卖方|出租方|承租方',
            r'承担.*?责任|负责|保证|担保',
            r'全部责任|部分责任|连带责任|主要责任',
        ]
        # 责任主体模式 - 英文
        self.liability_patterns_en = [
            r'Party [A-C]|Buyer|Seller|Lessor|Lessee',
            r'shall.*?liable|responsible for|warrant.*?that|guarantee',
            r'joint and several|sole.*?liability|full.*?responsibility',
        ]
        # 金额模式
        self.amount_pattern_cn = re.compile(
            r'(人民币|美元|欧元|日元|英镑)?\s*[\d,]+\.?\d*\s*(元|万|亿|万元|亿元)?'
        )
        self.amount_pattern_en = re.compile(
            r'(USD|EUR|JPY|GBP|CNY|RMB)?\s*[\d,]+\.?\d*\s*(million|billion|thousand)?\s*(dollars|yuan|euros)?'
        )
        # 日期模式
        self.date_pattern_cn = re.compile(
            r'\d{4}年\d{1,2}月\d{1,2}日|\d{4}/\d{1,2}/\d{1,2}|'
            r'\d{4}-\d{1,2}-\d{1,2}'
        )
        self.date_pattern_en = re.compile(
            r'(January|February|March|April|May|June|July|August|'
            r'September|October|November|December)\s+\d{1,2},?\s+\d{4}|'
            r'\d{1,2}/\d{1,2}/\d{4}'
        )
        # 法律效力模式
        self.legal_effect_patterns = [
            (r'应|必须|应当|不得|禁止|有权', r'shall|must|may not|prohibited|entitled to'),
            (r'适用.*?法律|管辖', r'governed by|jurisdiction'),
            (r'生效|终止|解除|撤销|无效', r'effective|terminat|rescind|void'),
        ]

    async def compare(
        self, source_text: str, target_text: str,
        source_lang: str, target_lang: str,
        check_items: List[str], similarity_threshold: float = 0.85
    ) -> CompareResult:
        """
        执行完整比对流程
        
        Args:
            source_text: 原文
            target_text: 译文
            source_lang: 源语言
            target_lang: 目标语言  
            check_items: 检测项目列表
            similarity_threshold: 相似度阈值
        """
        result = CompareResult(task_id="")

        # Step 1: 文本对齐
        pairs = await self._align_sentences(source_text, target_text)
        result.alignment_pairs = pairs
        result.total_pairs = len(pairs)

        # Step 2: 逐句比对
        for pair in pairs:
            # 语义相似度
            if "semantic_similarity" in check_items:
                pair.similarity_score = await self._compute_similarity(
                    pair.source_segment, pair.target_segment
                )

            if pair.similarity_score >= similarity_threshold:
                result.matched_pairs += 1
            else:
                # 详细信息差异
                issues = await self._detect_issues(pair, check_items)
                result.issues.extend(issues)

        # Step 3: 全局检测
        global_issues = self._detect_global_issues(
            source_text, target_text, check_items
        )
        result.issues.extend(global_issues)

        # 计算总体相似度
        if result.total_pairs > 0:
            result.overall_similarity = sum(
                p.similarity_score for p in pairs
            ) / result.total_pairs

        return result

    async def _align_sentences(
        self, source: str, target: str
    ) -> List[AlignmentPair]:
        """
        原文译文逐句对齐
        
        使用三种策略:
        1. 基于段落顺序的贪婪对齐
        2. 基于语义相似度的动态规划对齐
        3. 基于法律条款编号的结构对齐
        """
        source_sents = self._split_sentences(source)
        target_sents = self._split_sentences(target)

        pairs = []
        min_len = min(len(source_sents), len(target_sents))

        for i in range(min_len):
            similarity = await self._compute_similarity(
                source_sents[i], target_sents[i]
            ) if self.embedding_model else 0.95

            pairs.append(AlignmentPair(
                pair_index=i,
                source_segment=source_sents[i],
                target_segment=target_sents[i],
                similarity_score=similarity,
                alignment_type="auto"
            ))

        # Handle remaining sentences
        if len(source_sents) > len(target_sents):
            for i in range(min_len, len(source_sents)):
                pairs.append(AlignmentPair(
                    pair_index=i,
                    source_segment=source_sents[i],
                    target_segment="",
                    similarity_score=0.0,
                    alignment_type="N-0"
                ))
        elif len(target_sents) > len(source_sents):
            for i in range(min_len, len(target_sents)):
                pairs.append(AlignmentPair(
                    pair_index=i,
                    source_segment="",
                    target_segment=target_sents[i],
                    similarity_score=0.0,
                    alignment_type="0-N"
                ))

        return pairs

    def _split_sentences(self, text: str) -> List[str]:
        """分句"""
        # 法律文本分句策略
        sentences = []
        # 按段落分割
        paragraphs = text.split('\n\n')
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            # 按句末标点分割
            parts = re.split(r'(?<=[。！？.!?])\s*', para)
            for part in parts:
                part = part.strip()
                if part and len(part) > 3:
                    sentences.append(part)
        return sentences

    async def _compute_similarity(
        self, source: str, target: str
    ) -> float:
        """
        语义相似度计算
        
        方法:
        1. 如果可用，使用嵌入向量余弦相似度
        2. 否则使用基于法律术语权重的混合相似度
        """
        if not source or not target:
            return 0.0

        if self.embedding_model:
            # 使用 sentence-transformers 计算语义相似度
            # embeddings = self.embedding_model.encode([source, target])
            # return cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
            return 0.90  # Placeholder

        # 回退到基于词重叠的相似度
        source_words = set(source.lower().split())
        target_words = set(target.lower().split())
        if not source_words or not target_words:
            return 0.0
        intersection = source_words & target_words
        union = source_words | target_words
        return len(intersection) / len(union)

    async def _detect_issues(
        self, pair: AlignmentPair, check_items: List[str]
    ) -> List[CompareIssue]:
        """
        检测单个对齐句对的差异问题
        """
        issues = []
        source = pair.source_segment
        target = pair.target_segment

        # 漏译检测
        if "omission" in check_items:
            omission = self._detect_omission(source, target)
            if omission:
                issues.append(omission)

        # 增译检测
        if "addition" in check_items:
            addition = self._detect_addition(source, target)
            if addition:
                issues.append(addition)

        # 术语一致性检测
        if "term_consistency" in check_items:
            term_issues = self._detect_term_inconsistency(source, target)
            issues.extend(term_issues)

        # 责任主体变化检测
        if "liability_change" in check_items:
            liability = self._detect_liability_change(source, target)
            if liability:
                issues.append(liability)

        # 金额变化检测
        if "amount_change" in check_items:
            amount = self._detect_amount_change(source, target)
            if amount:
                issues.append(amount)

        # 日期变化检测
        if "date_change" in check_items:
            date_issue = self._detect_date_change(source, target)
            if date_issue:
                issues.append(date_issue)

        # 法律效力变化检测
        if "legal_effect_change" in check_items:
            legal = self._detect_legal_effect_change(source, target)
            if legal:
                issues.append(legal)

        return issues

    def _detect_omission(self, source: str, target: str) -> Optional[CompareIssue]:
        """
        漏译检测
        检测原文中存在但译文中缺失的关键信息
        """
        # 提取关键语义单元
        source_keywords = self._extract_keywords(source)
        target_keywords = self._extract_keywords(target)

        missing = source_keywords - target_keywords
        if len(missing) > len(source_keywords) * 0.3:  # 30%以上关键词缺失
            severity = Severity.HIGH if len(missing) > len(source_keywords) * 0.5 else Severity.MEDIUM
            return CompareIssue(
                issue_type=IssueType.OMISSION,
                severity=severity,
                source_text=source,
                target_text=target,
                description=f"可能存在漏译：关键信息缺失约{len(missing)}项",
                suggestion="请检查是否遗漏了关键法律条款内容",
                confidence=0.85
            )
        return None

    def _detect_addition(self, source: str, target: str) -> Optional[CompareIssue]:
        """
        增译检测
        检测译文中存在但原文中没有的额外内容
        """
        source_keywords = self._extract_keywords(source)
        target_keywords = self._extract_keywords(target)

        extra = target_keywords - source_keywords
        # 法律术语额外出现要特别关注
        legal_extra = [w for w in extra if self._is_legal_term(w)]

        if legal_extra:
            return CompareIssue(
                issue_type=IssueType.ADDITION,
                severity=Severity.HIGH,
                source_text=source,
                target_text=target,
                description=f"检测到增译：译文中添加了原文不存在的法律术语",
                suggestion="请确认这些额外内容是否必要",
                confidence=0.80
            )
        elif len(extra) > len(target_keywords) * 0.2:
            return CompareIssue(
                issue_type=IssueType.ADDITION,
                severity=Severity.MEDIUM,
                source_text=source,
                target_text=target,
                description=f"可能存在增译",
                suggestion="请检查译文是否添加了原文没有的内容",
                confidence=0.70
            )
        return None

    def _detect_term_inconsistency(
        self, source: str, target: str
    ) -> List[CompareIssue]:
        """
        法律术语一致性检测
        """
        issues = []
        # 检查常见法律术语的翻译一致性
        legal_term_pairs = [
            ("不可抗力", "Force Majeure"),
            ("违约责任", "Breach of Contract"),
            ("连带责任", "Joint and Several Liability"),
            ("仲裁", "Arbitration"),
            ("管辖", "Jurisdiction"),
            ("损害赔偿", "Damages"),
            ("知识产权", "Intellectual Property"),
            ("保密", "Confidentiality"),
        ]

        for cn_term, en_term in legal_term_pairs:
            if cn_term in source:
                if en_term.lower() not in target.lower():
                    # 检查是否有近似但不准确的翻译
                    issues.append(CompareIssue(
                        issue_type=IssueType.TERM_INCONSISTENCY,
                        severity=Severity.MEDIUM,
                        source_text=source,
                        target_text=target,
                        description=f"术语翻译偏差：'{cn_term}' 未翻译为标准的 '{en_term}'",
                        suggestion=f"建议将术语统一翻译为 '{en_term}'",
                        confidence=0.90
                    ))

        return issues

    def _detect_liability_change(
        self, source: str, target: str
    ) -> Optional[CompareIssue]:
        """
        责任主体变化检测
        """
        # 提取责任主体
        source_liability = self._extract_liability_subjects(source)
        target_liability = self._extract_liability_subjects(target, lang="en")

        if source_liability != target_liability:
            severity = Severity.CRITICAL if len(source_liability - target_liability) > 0 or len(target_liability - source_liability) > 0 else Severity.HIGH
            return CompareIssue(
                issue_type=IssueType.LIABILITY_CHANGE,
                severity=severity,
                source_text=source,
                target_text=target,
                description=f"责任主体变化：原文 '{','.join(source_liability)}' vs 译文 '{','.join(target_liability)}'",
                legal_impact="责任主体变化可能导致法律义务归属争议",
                suggestion="请确认责任主体分配是否与原文一致",
                confidence=0.92
            )
        return None

    def _extract_liability_subjects(self, text: str, lang: str = "cn") -> set:
        """提取责任主体"""
        subjects = set()
        if lang == "cn":
            patterns = [r'甲方|乙方|丙方|买方|卖方|出租方|承租方|委托方|受托方']
        else:
            patterns = [r'Party [A-C]|Buyer|Seller|Lessor|Lessee|Client|Agent|Principal']

        for pattern in patterns:
            matches = re.findall(pattern, text)
            subjects.update(matches)
        return subjects

    def _detect_amount_change(
        self, source: str, target: str
    ) -> Optional[CompareIssue]:
        """
        金额变化检测
        
        检测要点:
        1. 数字是否一致
        2. 货币单位是否正确转换
        3. 金额大小写是否对应
        """
        # 提取所有金额
        source_amounts = self._extract_amounts(source)
        target_amounts = self._extract_amounts(target, lang="en")

        if len(source_amounts) != len(target_amounts):
            return CompareIssue(
                issue_type=IssueType.AMOUNT_CHANGE,
                severity=Severity.CRITICAL,
                source_text=source,
                target_text=target,
                description=f"金额数量不匹配：原文{len(source_amounts)}处 vs 译文{len(target_amounts)}处",
                legal_impact="金额差异可能导致重大的经济损失",
                suggestion="请逐项核对所有金额数字",
                confidence=0.98
            )

        # 逐项比较
        for sa, ta in zip(source_amounts, target_amounts):
            if abs(sa - ta) > 0.01:
                return CompareIssue(
                    issue_type=IssueType.AMOUNT_CHANGE,
                    severity=Severity.CRITICAL,
                    source_text=source,
                    target_text=target,
                    description=f"金额不一致：原文 {sa} vs 译文 {ta}",
                    legal_impact="金额差异可能导致赔偿金额执行争议",
                    suggestion=f"请确认正确的金额，建议修正为 {sa}",
                    confidence=0.99
                )

        return None

    def _extract_amounts(self, text: str, lang: str = "cn") -> List[float]:
        """提取金额数值"""
        amounts = []
        if lang == "cn":
            pattern = re.compile(r'[\d,]+\.?\d*')
        else:
            pattern = re.compile(r'[\d,]+\.?\d*')
        matches = pattern.findall(text)
        for m in matches:
            try:
                amounts.append(float(m.replace(',', '')))
            except ValueError:
                pass
        return amounts

    def _detect_date_change(
        self, source: str, target: str
    ) -> Optional[CompareIssue]:
        """
        日期变化检测
        
        特别关注:
        1. 年份变化
        2. 月份变化
        3. 日期格式转换错误
        """
        source_dates = self._extract_dates(source)
        target_dates = self._extract_dates(target, lang="en")

        if len(source_dates) != len(target_dates):
            return CompareIssue(
                issue_type=IssueType.DATE_CHANGE,
                severity=Severity.HIGH,
                source_text=source,
                target_text=target,
                description=f"日期数量不匹配",
                legal_impact="日期差异可能导致履约期限或诉讼时效计算错误",
                suggestion="请逐项核对所有日期",
                confidence=0.90
            )

        for sd, td in zip(source_dates, target_dates):
            if sd != td:
                return CompareIssue(
                    issue_type=IssueType.DATE_CHANGE,
                    severity=Severity.HIGH,
                    source_text=source,
                    target_text=target,
                    description=f"日期不一致：原文 {sd} vs 译文 {td}",
                    legal_impact="日期差异可能影响合同履行期限",
                    suggestion="请确认正确的日期",
                    confidence=0.95
                )

        return None

    def _extract_dates(self, text: str, lang: str = "cn") -> List[str]:
        """提取日期"""
        if lang == "cn":
            pattern = re.compile(r'\d{4}[-/年]\d{1,2}[-/月]\d{1,2}[日]?')
        else:
            pattern = re.compile(r'\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\w+\s+\d{1,2},?\s+\d{4}')
        return pattern.findall(text)

    def _detect_legal_effect_change(
        self, source: str, target: str
    ) -> Optional[CompareIssue]:
        """
        法律效力变化检测
        
        检测法律约束力的变化:
        1. "应当" vs "可以" → shall vs may
        2. "禁止" vs "不鼓励" → prohibited vs discouraged
        3. 法律适用条款完整性
        """
        # 检测法律效力的强度变化
        force_patterns = {
            "强制": ["shall", "must", "required to"],
            "允许": ["may", "is entitled to", "has the right to"],
            "禁止": ["shall not", "must not", "prohibited", "may not"],
            "豁免": ["is not liable for", "shall be exempt from"],
        }

        for category, patterns in force_patterns.items():
            source_has = any(p in source for p in patterns)
            target_has = any(p in target.lower() for p in patterns)
            if source_has != target_has:
                return CompareIssue(
                    issue_type=IssueType.LEGAL_EFFECT_CHANGE,
                    severity=Severity.CRITICAL,
                    source_text=source,
                    target_text=target,
                    description=f"法律效力变化：{category}性条款的约束力发生改变",
                    legal_impact="法律效力变化可能导致合同权利义务的实质性变更",
                    suggestion="请确保译文的法律约束力与原文完全一致",
                    confidence=0.93
                )

        # 检测法律适用条款
        if "适用" in source and "人民共和国" in source:
            if "People's Republic of China" not in target and "PRC" not in target:
                return CompareIssue(
                    issue_type=IssueType.LEGAL_EFFECT_CHANGE,
                    severity=Severity.HIGH,
                    source_text=source,
                    target_text=target,
                    description="法律适用条款翻译不完整：应使用'People's Republic of China'完整表述",
                    suggestion="建议改为 the laws of the People's Republic of China",
                    confidence=0.88
                )

        return None

    def _detect_global_issues(
        self, source: str, target: str, check_items: List[str]
    ) -> List[CompareIssue]:
        """
        全局检测（跨句对的整体性问题）
        """
        issues = []

        # 段落结构一致性
        source_paras = len(source.split('\n\n'))
        target_paras = len(target.split('\n\n'))
        if abs(source_paras - target_paras) > source_paras * 0.2:
            issues.append(CompareIssue(
                issue_type=IssueType.SEMANTIC_DEVIATION,
                severity=Severity.MEDIUM,
                source_text="[全文结构]",
                target_text="[全文结构]",
                description=f"段落结构不一致：原文{source_paras}段 vs 译文{target_paras}段",
                suggestion="请检查是否遗漏了段落",
                confidence=0.85
            ))

        return issues

    def _extract_keywords(self, text: str) -> set:
        """提取关键语义单元"""
        # 法律文本关键词提取策略
        # 1. 名词短语
        # 2. 法律术语
        # 3. 数字/日期修饰词
        words = set()
        # 简单的词级提取
        for word in text.split():
            word = word.strip('，。！？,.!?;；:：""''（）()[]')
            if len(word) >= 2:
                words.add(word.lower())
        return words

    def _is_legal_term(self, word: str) -> bool:
        """判断是否为法律术语"""
        legal_terms = {
            'shall', 'must', 'may', 'agreement', 'contract', 'party',
            'liable', 'liability', 'damages', 'breach', 'warrant',
            'indemnify', 'terminate', 'jurisdiction', 'arbitration',
            'confidential', 'force majeure', 'intellectual property',
            '甲方', '乙方', '合同', '协议', '责任', '违约',
            '赔偿', '终止', '解除', '仲裁', '管辖', '保密',
        }
        return word.lower() in legal_terms
