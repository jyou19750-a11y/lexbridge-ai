<template>
  <div class="translation-create">
    <div class="page-header">
      <el-page-header @back="$router.back()" content="创建翻译任务" />
    </div>

    <el-card shadow="never" style="max-width: 800px; margin-top: 16px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px" size="default">
        <el-form-item label="任务名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入任务名称，如：并购协议中译英" />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="源语言" prop="source_lang">
              <el-select v-model="form.source_lang" placeholder="选择源语言" style="width: 100%">
                <el-option v-for="l in languages" :key="l.code" :label="l.name" :value="l.code" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="目标语言" prop="target_lang">
              <el-select v-model="form.target_lang" placeholder="选择目标语言" style="width: 100%">
                <el-option v-for="l in languages" :key="l.code" :label="l.name" :value="l.code"
                  :disabled="l.code === form.source_lang" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="上传文件" prop="file">
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            :on-change="handleFileChange"
            :on-remove="handleFileRemove"
            :accept="'.docx,.pdf,.txt'"
            drag
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">支持 .docx / .pdf / .txt 格式，单文件最大 50MB</div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item label="翻译引擎">
          <el-radio-group v-model="form.engine_type">
            <el-radio-button value="llm">大模型翻译</el-radio-button>
            <el-radio-button value="hybrid">大模型+记忆库</el-radio-button>
            <el-radio-button value="tm">记忆库匹配</el-radio-button>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="术语库">
          <el-select v-model="form.terminology_base_id" placeholder="选择术语库（可选）" clearable style="width: 100%">
            <el-option label="中国合同法术语库" value="1" />
            <el-option label="公司法术语库" value="2" />
            <el-option label="知识产权术语库" value="3" />
          </el-select>
        </el-form-item>

        <el-divider content-position="left">高级选项</el-divider>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="文体风格">
              <el-select v-model="form.options.formal_style" style="width: 100%">
                <el-option :value="true" label="正式（法律文书标准）" />
                <el-option :value="false" label="通用" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="术语优先级">
              <el-select v-model="form.options.glossary_priority" style="width: 100%">
                <el-option value="high" label="高（优先使用术语库）" />
                <el-option value="medium" label="中（术语库参考）" />
                <el-option value="low" label="低（大模型自主判断）" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="关联项目">
          <el-select v-model="form.project_id" placeholder="选择关联项目（可选）" clearable style="width: 100%">
            <el-option label="中美合资企业合同项目" value="1" />
            <el-option label="跨国知识产权项目" value="2" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit" style="width: 150px">
            {{ submitting ? '创建中...' : '创建任务' }}
          </el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { translationApi } from '@/api/translation'
import { uploadApi } from '@/api/upload'
import { ElMessage } from 'element-plus'
import type { UploadFile } from 'element-plus'

const router = useRouter()
const formRef = ref()
const uploadRef = ref()
const submitting = ref(false)
const uploadedFile = ref<UploadFile | null>(null)

const form = reactive({
  name: '',
  source_lang: 'zh-CN',
  target_lang: 'en-US',
  file: null as any,
  engine_type: 'llm' as string,
  terminology_base_id: '',
  project_id: '',
  options: {
    preserve_formatting: true,
    formal_style: true,
    glossary_priority: 'high'
  }
})

const languages = [
  { code: 'zh-CN', name: '中文 (简体)' }, { code: 'en-US', name: 'English' },
  { code: 'ja-JP', name: '日本語' }, { code: 'ko-KR', name: '한국어' },
  { code: 'fr-FR', name: 'Français' }, { code: 'de-DE', name: 'Deutsch' },
  { code: 'es-ES', name: 'Español' }, { code: 'ru-RU', name: 'Русский' },
  { code: 'ar-SA', name: 'العربية' }, { code: 'pt-BR', name: 'Português' }
]

const rules = {
  name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  source_lang: [{ required: true, message: '请选择源语言', trigger: 'change' }],
  target_lang: [{ required: true, message: '请选择目标语言', trigger: 'change' }],
  file: [{ required: true, message: '请上传文件', trigger: 'change' }]
}

function handleFileChange(file: UploadFile) {
  uploadedFile.value = file
  form.file = file.raw
}

function handleFileRemove() {
  uploadedFile.value = null
  form.file = null
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    // 1. Upload file
    let fileId = ''
    if (form.file) {
      const uploadRes = await uploadApi.uploadFile(form.file)
      fileId = uploadRes.data.id
    }

    // 2. Create translation task
    await translationApi.createTask({
      name: form.name,
      source_lang: form.source_lang,
      target_lang: form.target_lang,
      source_file_id: fileId,
      terminology_base_id: form.terminology_base_id || undefined,
      project_id: form.project_id || undefined,
      engine_type: form.engine_type as any,
      use_tm: form.engine_type !== 'llm',
      options: form.options
    })

    ElMessage.success('翻译任务创建成功')
    router.push('/translation')
  } catch (e: any) {
    ElMessage.error(e.message || '创建失败')
  } finally {
    submitting.value = false
  }
}
</script>
