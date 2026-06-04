<template>
  <div class="compare-create">
    <div class="page-header">
      <el-page-header @back="$router.back()" content="创建文档比对任务" />
    </div>

    <el-card shadow="never" style="max-width: 800px; margin-top: 16px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-form-item label="任务名称" prop="name">
          <el-input v-model="form.name" placeholder="如：合同中英比对" />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="源语言" prop="source_lang">
              <el-select v-model="form.source_lang" style="width: 100%">
                <el-option v-for="l in langs" :key="l.code" :label="l.name" :value="l.code" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="目标语言" prop="target_lang">
              <el-select v-model="form.target_lang" style="width: 100%">
                <el-option v-for="l in langs" :key="l.code" :label="l.name" :value="l.code" :disabled="l.code === form.source_lang" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="原文文档" prop="sourceFile">
              <el-upload :auto-upload="false" :limit="1" :on-change="(f: any) => form.sourceFile = f.raw" drag>
                <el-icon><UploadFilled /></el-icon>
                <div class="el-upload__text">上传原文</div>
              </el-upload>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="译文文档" prop="targetFile">
              <el-upload :auto-upload="false" :limit="1" :on-change="(f: any) => form.targetFile = f.raw" drag>
                <el-icon><UploadFilled /></el-icon>
                <div class="el-upload__text">上传译文</div>
              </el-upload>
            </el-form-item>
          </el-col>
        </el-row>

        <el-divider content-position="left">检测项目</el-divider>
        <el-form-item label="检测项">
          <el-checkbox-group v-model="form.check_items">
            <el-row :gutter="12">
              <el-col :span="8" v-for="item in checkItems" :key="item.value">
                <el-checkbox :value="item.value" :label="item.label" />
              </el-col>
            </el-row>
          </el-checkbox-group>
        </el-form-item>

        <el-form-item label="相似度阈值">
          <el-slider v-model="form.similarity_threshold" :min="0.5" :max="1" :step="0.05" show-input style="width: 300px" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit" style="width: 150px">创建任务</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { compareApi } from '@/api/compare'
import { uploadApi } from '@/api/upload'
import { ElMessage } from 'element-plus'

const router = useRouter()
const formRef = ref()
const submitting = ref(false)

const langs = [
  { code: 'zh-CN', name: '中文' }, { code: 'en-US', name: 'English' },
  { code: 'ja-JP', name: '日本語' }, { code: 'ko-KR', name: '한국어' },
  { code: 'fr-FR', name: 'Français' }, { code: 'de-DE', name: 'Deutsch' }
]

const checkItems = [
  { value: 'semantic_similarity', label: '语义相似度' },
  { value: 'term_consistency', label: '术语一致性' },
  { value: 'omission', label: '漏译检测' },
  { value: 'addition', label: '增译检测' },
  { value: 'liability_change', label: '责任主体变化' },
  { value: 'amount_change', label: '金额变化' },
  { value: 'date_change', label: '日期变化' },
  { value: 'legal_effect_change', label: '法律效力变化' }
]

const form = reactive({
  name: '',
  source_lang: 'zh-CN',
  target_lang: 'en-US',
  sourceFile: null as any,
  targetFile: null as any,
  check_items: checkItems.map(i => i.value),
  similarity_threshold: 0.85
})

const rules = {
  name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  source_lang: [{ required: true, message: '请选择源语言', trigger: 'change' }],
  target_lang: [{ required: true, message: '请选择目标语言', trigger: 'change' }]
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    let sourceId = '', targetId = ''
    if (form.sourceFile) { const r = await uploadApi.uploadFile(form.sourceFile); sourceId = r.data.id }
    if (form.targetFile) { const r = await uploadApi.uploadFile(form.targetFile); targetId = r.data.id }

    await compareApi.createTask({
      name: form.name,
      source_lang: form.source_lang,
      target_lang: form.target_lang,
      source_file_id: sourceId,
      target_file_id: targetId,
      check_items: form.check_items,
      similarity_threshold: form.similarity_threshold
    })

    ElMessage.success('创建成功')
    router.push('/compare')
  } catch (e: any) {
    ElMessage.error(e.message || '创建失败')
  } finally {
    submitting.value = false
  }
}
</script>
