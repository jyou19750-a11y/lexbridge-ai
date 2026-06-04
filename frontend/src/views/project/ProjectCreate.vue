<template>
  <div class="project-create">
    <div class="page-header">
      <el-page-header @back="$router.back()" content="创建项目" />
    </div>
    <el-card shadow="never" style="max-width: 700px; margin-top: 16px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="项目名称" prop="name">
          <el-input v-model="form.name" placeholder="如：中美合资企业合同翻译项目" />
        </el-form-item>
        <el-form-item label="项目描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="描述项目背景和目标" />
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
        <el-form-item label="截止日期">
          <el-date-picker v-model="form.deadline" type="date" placeholder="选择截止日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="术语库">
          <el-select v-model="form.terminology_base_ids" multiple placeholder="选择关联术语库" style="width: 100%">
            <el-option label="中国合同法术语库" value="1" />
            <el-option label="公司法术语库" value="2" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit" style="width: 150px">创建项目</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { projectApi } from '@/api/project'
import { ElMessage } from 'element-plus'

const router = useRouter()
const formRef = ref()
const submitting = ref(false)
const langs = [
  { code: 'zh-CN', name: '中文' }, { code: 'en-US', name: 'English' },
  { code: 'ja-JP', name: '日本語' }, { code: 'ko-KR', name: '한국어' },
  { code: 'fr-FR', name: 'Français' }, { code: 'de-DE', name: 'Deutsch' }
]

const form = reactive({
  name: '', description: '', source_lang: 'zh-CN', target_lang: 'en-US',
  deadline: '', terminology_base_ids: [] as string[]
})

const rules = {
  name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  source_lang: [{ required: true, message: '请选择源语言', trigger: 'change' }],
  target_lang: [{ required: true, message: '请选择目标语言', trigger: 'change' }]
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    await projectApi.createProject(form)
    ElMessage.success('项目创建成功')
    router.push('/projects')
  } catch (e: any) { ElMessage.error(e.message || '创建失败') }
  finally { submitting.value = false }
}
</script>
