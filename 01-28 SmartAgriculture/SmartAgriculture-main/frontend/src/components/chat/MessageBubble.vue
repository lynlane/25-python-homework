<template>
  <div :class="['intelligent-assistant-message', messageType]">
    <div class="message-avatar">
      <svg-icon v-if="!isUser" icon-class="example" class="assistant-avatar" />
    </div>
    <div class="message-content-wrapper">
      <!-- 可折叠的思考过程块 -->
      <div v-if="!isUser && !isInitialGreeting" class="thought-process-section">
        <div class="thought-process-header" @click="toggleThoughtProcess">
          <span class="thought-process-title">{{ processTitle }}</span>
          <span class="thought-process-toggle">{{ thoughtProcessExpanded ? '▼' : '▶' }}</span>
        </div>
        <div v-if="thoughtProcessExpanded && thoughtProcess.length > 0" class="thought-process-content">
          <div v-for="(item, index) in thoughtProcess" :key="index" class="thought-process-item">
            <span class="thought-process-text">{{ item }}</span>
          </div>
        </div>
      </div>
      
      <div class="message-bubble" v-html="formattedContent"></div>
      
      <div class="message-time">{{ formattedTime }}</div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'MessageBubble',
  props: {
    content: {
      type: String,
      default: ''
    },
    type: {
      type: String,
      default: 'assistant'
    },
    timestamp: {
      type: Date,
      default: () => new Date()
    },
    isLoading: {
      type: Boolean,
      default: false
    },
    thoughtProcess: {
      type: Array,
      default: () => []
    }
  },
  data() {
    return {
      thoughtProcessExpanded: true // 默认展开思考过程
    }
  },
  mounted() {
    // 【functioncall调试】检查思考过程数据
    console.log('【functioncall调试】MessageBubble接收的thoughtProcess:', this.thoughtProcess);
    console.log('【functioncall调试】思考过程长度:', this.thoughtProcess.length);
  },
  computed: {
    isUser() {
      return this.type === 'user'
    },
    isInitialGreeting() {
      return this.content === '您好！我是果园助手，有什么可以帮助您的吗？'
    },
    messageType() {
      return this.isUser ? 'user-message' : 'assistant-message'
    },
    formattedTime() {
      return this.timestamp.toLocaleTimeString('zh-CN', {
        hour: '2-digit',
        minute: '2-digit'
      })
    },
    formattedContent() {
      return this.content
        .replace(/\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/`(.*?)`/g, '<code>$1</code>')
    },
    processTitle() {
      if (this.isLoading) {
        return '等待模型响应'
      } else if (this.thoughtProcess.length > 0 && !this.content) {
        return '思考中…'
      } else {
        return '思考过程'
      }
    }
  },
  methods: {
    toggleThoughtProcess() {
      this.thoughtProcessExpanded = !this.thoughtProcessExpanded
    }
  }
}
</script>

<style scoped>
.intelligent-assistant-message {
  display: flex;
  padding: 12px 20px;
  gap: 12px;
}

.intelligent-assistant-message + .intelligent-assistant-message {
  margin-top: 8px;
}

.message-avatar img,
.message-avatar .assistant-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  object-fit: cover;
}

.message-avatar .assistant-avatar {
  fill: #333;
}

.message-content-wrapper {
  flex: 1;
  min-width: 0;
}

.message-bubble {
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 14px;
  line-height: 1.6;
  word-break: break-word;
}

.assistant-message .message-bubble {
  background: #f2f3f5;
  color: #333;
  border-top-left-radius: 2px;
}

.user-message .message-bubble {
  background: #e6f1fc;
  color: #333;
  border-top-right-radius: 2px;
}

.message-time {
  font-size: 11px;
  color: #999;
  margin-top: 4px;
}

.user-message .message-time {
  text-align: right;
}

.intelligent-assistant-message ::v-deep code {
  background: rgba(0, 0, 0, 0.06);
  padding: 2px 4px;
  border-radius: 4px;
  font-family: 'SF Mono', Monaco, Consolas, monospace;
  font-size: 13px;
}

.intelligent-assistant-message ::v-deep strong {
  font-weight: 600;
}

.loading-indicator {
  display: flex;
  gap: 4px;
  padding: 8px 0;
}

.loading-indicator span {
  width: 8px;
  height: 8px;
  background: #999;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out both;
}

.loading-indicator span:nth-child(1) {
  animation-delay: -0.32s;
}

.loading-indicator span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes bounce {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}

/* 思考过程样式 */
.thought-process-section {
  margin-top: 8px;
  border-radius: 8px;
  overflow: hidden;
}

.thought-process-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 10px;
  background: #f8f9fa;
  cursor: pointer;
  border-radius: 4px;
  font-size: 12px;
}

.thought-process-header:hover {
  background: #e9ecef;
}

.thought-process-title {
  font-weight: 500;
  color: #666;
}

.thought-process-toggle {
  font-size: 10px;
  color: #999;
  transition: transform 0.2s ease;
}

.thought-process-content {
  padding: 10px;
  background: #f8f9fa;
  border-top: 1px solid #e9ecef;
  font-size: 12px;
  line-height: 1.4;
}

.thought-process-item {
  margin-bottom: 6px;
  padding-left: 12px;
  position: relative;
}

.thought-process-item::before {
  content: "•";
  position: absolute;
  left: 0;
  color: #999;
}

.thought-process-text {
  color: #666;
}

.thought-process-item:last-child {
  margin-bottom: 0;
}
</style>
