<template>
  <div class="vcopilot-draggable-container-root vcopilot-draggable vcopilot-theme-root" v-if="visible">
    <div class="vcopilot-draggable-content vcopilot-draggable-widescreen">
      <div class="vcopilot-draggable-header">
        <ChatHeader 
          title="果园助手" 
          @close="close"
        />
      </div>
      <div class="vcopilot-draggable-body">
        <section style="height: 100%;">
          <ChatBody
            ref="chatBody"
            :messages="messages"
            :loading="loading"
            :show-welcome="showWelcome"
            :show-skill-cards="showSkillCards"
            :show-recommend-questions="showRecommendQuestions"
            :skill-cards="skillCards"
            :recommend-questions="recommendQuestions"
            :scroll-offset="scrollOffset"
            @skill-click="handleSkillClick"
            @question-select="handleQuestionSelect"
          />
        </section>
      </div>
      <div class="intelligent-assistant-chat-bottom"></div>
      <ChatFooter
        ref="chatFooter"
        :placeholder="placeholder"
        :max-length="2000"
        :skills="footerSkills"
        :can-send="canSend"
        :can-new-chat="canNewChat"
        @send="handleSend"
        @new-chat="handleNewChat"
        @skill-click="handleFooterSkillClick"
        @image-upload="handleImageUpload"
        @input-change="handleInputChange"
        @focus="handleFocus"
      />
    </div>
  </div>
</template>

<script>
import ChatHeader from './chat/ChatHeader.vue'
import ChatBody from './chat/ChatBody.vue'
import ChatFooter from './chat/ChatFooter.vue'

export default {
  name: 'ChatWindow',
  components: {
    ChatHeader,
    ChatBody,
    ChatFooter
  },
  model: {
    prop: 'visible',
    event: 'update:visible'
  },
  props: {
    visible: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      messages: [
        {
          type: 'assistant',
          content: '您好！我是果园助手，有什么可以帮助您的吗？',
          timestamp: new Date(),
          isLoading: false
        }
      ],
      loading: false,
      showWelcome: false,
      showSkillCards: true,
      showRecommendQuestions: true,
      scrollOffset: 0,
      placeholder: '请将您遇到的问题告诉我',
      footerSkills: [
        {
          id: 1,
          name: '知识问答',
          icon: 'https://eps-common-public.tos-cn-beijing.volces.com/eps-knowledge-sys/resource/agent_skill/1/Footer%E6%8A%80%E8%83%BDicon-%E7%9F%A5%E8%AF%86%E9%97%AE%E7%AD%94.png'
        }
      ],
      skillCards: [
        {
          title: '欠费分析',
          description: '分析欠费原因',
          icon: 'https://eps-common-public.tos-cn-beijing.volces.com/eps-knowledge-sys/resource/agent_skill/9/%E6%8E%A8%E8%8D%90%E5%8A%9F%E8%83%BDicon_%E4%BD%99%E9%A2%9D%E6%9F%A5%E8%AF%A2.png',
          banner: 'https://eps-common-public.tos-cn-beijing.volces.com/eps-knowledge-sys/resource/agent_skill/9/%E6%8E%A8%E8%8D%90%E5%8A%9F%E8%83%BD%E9%85%8D%E5%9B%BE_%E8%B4%B9%E7%94%A8%E4%B8%AD%E5%BF%83.png',
          type: 'primary'
        },
        {
          title: '账单查询',
          description: '帮您查询当前消费账单数据',
          icon: 'https://eps-common-public.tos-cn-beijing.volces.com/eps-knowledge-sys/resource/agent_skill/9/%E6%8E%A8%E8%8D%90%E5%8A%9F%E8%83%BDicon_%E8%B4%A6%E5%8D%95%E6%9F%A5%E8%AF%A2.png',
          banner: null,
          type: 'normal'
        }
      ],
      recommendQuestions: [
        'Doubao-Seed-1.6/250615 对比 Doubao-1.5-pro/250115 有哪些优势？',
        '账户已经充值，为什么调用大模型时提示额度用完或欠费？',
        'Doubao API如何上传PDF、PPT、EXCEL文件并解析？',
        '豆包(Doubao) 大模型是否支持联网搜索',
        '如何诊断API的报错信息？'
      ],
      checkboxStatus: false,
      lastProcessedLine: 0,
      canNewChat: true
    }
  },
  computed: {
    canSend() {
      return this.messages.length > 0 && !this.loading
    }
  },
  methods: {
    close() {
      this.$emit('update:visible', false)
    },
    handleSend(message) {
      if (!message.trim()) return

      this.messages.push({
        type: 'user',
        content: message,
        timestamp: new Date(),
        isLoading: false
      })

      this.showWelcome = false
      this.showSkillCards = false
      this.showRecommendQuestions = false

      const messageCopy = message
      const checkboxStatus = this.checkboxStatus

      const systemMessageIndex = this.messages.length
      this.messages.push({
        type: 'assistant',
        content: '',
        timestamp: new Date(),
        isLoading: true,
        thoughtProcess: [] // 初始化思考过程数组
      })

      this.sendToBackend(messageCopy, checkboxStatus, systemMessageIndex)
    },
    sendToBackend(message, checkboxStatus, systemMessageIndex) {
      // 使用流式接口获取实时思考过程
      const url = 'http://localhost:54311/chat-with-functioncall-stream'
      const xhr = new XMLHttpRequest()
      xhr.open('POST', url, true)
      xhr.setRequestHeader('Content-Type', 'application/json')
      xhr.responseType = 'text'
      
      // 记录上次处理的响应长度，避免重复处理
      let lastResponseLength = 0
      
      xhr.onprogress = (event) => {
        // 处理流式响应，移除lengthComputable检查
        const responseText = xhr.responseText
        
        // 只处理新添加的部分
        if (responseText.length > lastResponseLength) {
          const newContent = responseText.substring(lastResponseLength)
          lastResponseLength = responseText.length
          
          const lines = newContent.split('\n\n')
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const dataStr = line.substring(6)
              if (dataStr) {
                try {
                  const data = JSON.parse(dataStr)
                  // 处理不同类型的事件
                  if (data.type === 'thought') {
                      // 实时添加思考过程
                      // 使用Vue的响应式方法确保Vue能够检测到变化
                      this.messages[systemMessageIndex].thoughtProcess.push(data.content)
                      // 强制更新视图
                      this.$forceUpdate()
                      // 打印调试信息
                      console.log('【functioncall调试】实时添加思考过程:', data.content)
                      console.log('【functioncall调试】当前思考过程长度:', this.messages[systemMessageIndex].thoughtProcess.length)
                    } else if (data.type === 'toolcall') {
                      // 实时添加工具调用信息
                      // 使用Vue的响应式方法确保Vue能够检测到变化
                      this.messages[systemMessageIndex].thoughtProcess.push(data.content)
                      // 强制更新视图
                      this.$forceUpdate()
                      // 打印调试信息
                      console.log('【functioncall调试】实时添加工具调用信息:', data.content)
                      console.log('【functioncall调试】当前思考过程长度:', this.messages[systemMessageIndex].thoughtProcess.length)
                    } else if (data.type === 'final') {
                      // 处理最终回答
                      if (data.data.code === 200) {
                        this.messages[systemMessageIndex].content = data.data.message
                        this.messages[systemMessageIndex].isLoading = false
                        // 打印调试信息
                        console.log('【functioncall调试】收到最终回答:', data.data.message)
                        console.log('【functioncall调试】最终思考过程:', data.data.thoughtProcess)
                      } else {
                        this.messages[systemMessageIndex].content = data.data.message || '发送消息失败，请稍后重试'
                        this.messages[systemMessageIndex].isLoading = false
                      }
                    } else if (data.code === 200 && data.thoughtProcess) {
                    // 处理传统响应格式
                    this.messages[systemMessageIndex].content = data.message
                    this.messages[systemMessageIndex].isLoading = false
                    this.messages[systemMessageIndex].thoughtProcess = data.thoughtProcess
                  } else if (data.code === 500) {
                    // 处理错误
                    this.messages[systemMessageIndex].content = data.message || '发送消息失败，请稍后重试'
                    this.messages[systemMessageIndex].isLoading = false
                  }
                } catch (e) {
                  console.error('【functioncall调试】解析流式响应失败:', e)
                }
              }
            }
          }
        }
      }

      xhr.onload = () => {
        if (xhr.status === 200) {
          // 响应结束，确保isLoading设置为false
          if (this.messages[systemMessageIndex].isLoading) {
            this.messages[systemMessageIndex].isLoading = false
          }
        } else {
          this.messages[systemMessageIndex].content = '发送消息失败，请稍后重试'
          this.messages[systemMessageIndex].isLoading = false
        }
        this.loading = false
      }

      xhr.onerror = () => {
        this.messages[systemMessageIndex].content = '发送消息失败，请稍后重试'
        this.messages[systemMessageIndex].isLoading = false
        this.loading = false
      }

      this.loading = true
      xhr.send(JSON.stringify({
        message: message,
        checkbox_status: checkboxStatus
      }))
    },
    handleNewChat() {
      this.messages = [
        {
          type: 'assistant',
          content: '您好！我是果园助手，有什么可以帮助您的吗？',
          timestamp: new Date(),
          isLoading: false
        }
      ]
      this.showWelcome = false
      this.showSkillCards = true
      this.showRecommendQuestions = true
    },
    handleSkillClick(skill) {
      console.log('技能点击:', skill)
      this.$emit('skill-click', skill)
    },
    handleFooterSkillClick(skill) {
      console.log('底部技能点击:', skill)
      this.$emit('skill-click', skill)
    },
    handleQuestionSelect(question) {
      this.handleSend(question)
    },
    handleImageUpload(file) {
      console.log('图片上传:', file)
      this.$emit('image-upload', file)
    },
    handleInputChange(value) {
      this.$emit('input-change', value)
    },
    handleFocus() {
      this.$emit('focus')
    }
  }
}
</script>

<style scoped>
.vcopilot-draggable-container-root {
  position: fixed;
  bottom: 80px;
  right: 20px;
  width: 420px;
  height: 580px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.15);
  display: flex;
  flex-direction: column;
  z-index: 1100;
  transform: translateZ(0);
}

.vcopilot-draggable-widescreen {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.vcopilot-draggable-header {
  flex-shrink: 0;
}

.vcopilot-draggable-body {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.vcopilot-draggable-body section {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.intelligent-assistant-chat-bottom {
  height: 0;
}

@media (max-width: 480px) {
  .vcopilot-draggable-container-root {
    width: calc(100vw - 40px);
    height: calc(100vh - 160px);
    right: 20px;
    bottom: 20px;
  }
}
</style>
