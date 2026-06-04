<template>
  <div>
    <h3 style="margin-bottom: 20px">系统设置</h3>
    <el-card shadow="never" style="max-width: 700px">
      <el-form label-width="140px">
        <el-divider content-position="left">翻译设置</el-divider>
        <el-form-item label="默认翻译引擎">
          <el-select v-model="settings.translation_engine" style="width: 200px">
            <el-option label="大模型翻译" value="llm" />
            <el-option label="混合模式" value="hybrid" />
          </el-select>
        </el-form-item>
        <el-form-item label="最大文件大小">
          <el-input-number v-model="settings.max_file_size_mb" :min="1" :max="500" /> MB
        </el-form-item>
        <el-form-item label="支持的文件格式">
          <el-checkbox-group v-model="settings.allowed_formats">
            <el-checkbox value="docx" label="DOCX" />
            <el-checkbox value="pdf" label="PDF" />
            <el-checkbox value="txt" label="TXT" />
          </el-checkbox-group>
        </el-form-item>

        <el-divider content-position="left">安全设置</el-divider>
        <el-form-item label="Token 过期时间">
          <el-input-number v-model="settings.token_expire_min" :min="15" :max="1440" /> 分钟
        </el-form-item>
        <el-form-item label="最大登录尝试">
          <el-input-number v-model="settings.max_login_attempts" :min="1" :max="10" /> 次
        </el-form-item>
        <el-form-item label="密码最小长度">
          <el-input-number v-model="settings.min_password_length" :min="6" :max="32" />
        </el-form-item>

        <el-divider content-position="left">通知设置</el-divider>
        <el-form-item label="邮件通知">
          <el-switch v-model="settings.email_notifications" />
        </el-form-item>
        <el-form-item label="SMTP 服务器">
          <el-input v-model="settings.smtp_host" style="width: 300px" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="saveSettings">保存设置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive } from 'vue'
import { ElMessage } from 'element-plus'

const settings = reactive({
  translation_engine: 'llm',
  max_file_size_mb: 50,
  allowed_formats: ['docx', 'pdf', 'txt'],
  token_expire_min: 60,
  max_login_attempts: 5,
  min_password_length: 8,
  email_notifications: true,
  smtp_host: 'smtp.company.com'
})

function saveSettings() { ElMessage.success('设置已保存') }
</script>
