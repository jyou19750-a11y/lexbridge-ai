<template>
  <div class="workflow-detail">
    <div class="page-header">
      <el-page-header @back="$router.back()" content="工作流详情" />
    </div>

    <el-card shadow="never" style="margin-top: 16px; max-width: 600px">
      <template #header><span class="card-title">合资合同正文翻译 - 审核流程</span></template>

      <el-steps :active="2" direction="vertical" size="default" style="margin: 20px 0">
        <el-step title="翻译" description="张译 · 2026-06-02 完成" status="success">
          <template #description>
            <div style="font-size: 12px; color: #999">耗时: 48小时 · 质量评分: 92</div>
          </template>
        </el-step>
        <el-step title="自检" description="张译 · 2026-06-03 完成" status="success" />
        <el-step title="一审" description="王审 · 进行中" status="process">
          <template #description>
            <div style="margin-top: 8px">
              <el-input type="textarea" :rows="2" placeholder="审核意见..." style="margin-bottom: 8px" />
              <el-button type="primary" size="small">通过</el-button>
              <el-button type="danger" size="small" plain>驳回修改</el-button>
            </div>
          </template>
        </el-step>
        <el-step title="二审" description="赵审 · 等待中" status="wait" />
        <el-step title="终审" description="项目经理 · 等待中" status="wait" />
      </el-steps>

      <el-divider />

      <h4 style="margin-bottom: 12px">审核日志</h4>
      <el-timeline>
        <el-timeline-item timestamp="2026-06-03 14:30" placement="top">
          <el-card shadow="never">
            <p><strong>张译</strong> 提交自检</p>
            <p style="font-size: 13px; color: var(--lex-text-secondary)">已完成全文翻译和初步自检，术语使用正确率95%</p>
          </el-card>
        </el-timeline-item>
        <el-timeline-item timestamp="2026-06-02 16:00" placement="top">
          <el-card shadow="never">
            <p><strong>张译</strong> 完成翻译</p>
            <p style="font-size: 13px; color: var(--lex-text-secondary)">共计15300字，翻译完成</p>
          </el-card>
        </el-timeline-item>
        <el-timeline-item timestamp="2026-06-01 09:00" placement="top">
          <el-card shadow="never">
            <p><strong>张明</strong> 分配任务</p>
            <p style="font-size: 13px; color: var(--lex-text-secondary)">将翻译任务分配给张译，审核分配给王审</p>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </el-card>
  </div>
</template>

<script setup lang="ts">

</script>

<style scoped>
.card-title { font-size: 15px; font-weight: 600; }
</style>
