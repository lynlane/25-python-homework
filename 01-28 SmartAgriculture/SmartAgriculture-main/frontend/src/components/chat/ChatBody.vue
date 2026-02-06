<template>
  <div class="intelligent-assistant-chat" id="chatWrapper">
    <div class="intelligent-assistant-chat-container" id="chatContainer" :style="{ transform: `translateY(${scrollOffset}px)` }">
      <!-- <div v-if="loading" class="chat-loading" id="chatLoading">
        <div class="loading-spinner"></div>
      </div> -->
      
      <div class="messages-wrapper">
        <MessageBubble
          v-for="(message, index) in messages"
          :key="index"
          :content="message.content"
          :type="message.type"
          :timestamp="message.timestamp"
          :isLoading="message.isLoading"
          :thoughtProcess="message.thoughtProcess || []"
        />
      </div>

      <div v-if="showWelcome" class="welcome-section">
        <div class="welcome-avatar">
          <svg-icon icon-class="example" class="assistant-avatar" />
        </div>
        <div class="welcome-content">
          <h3>果园助手</h3>
          <p>您好！我是果园助手，有什么可以帮您的吗？</p>
        </div>
      </div>

      <!-- <div v-if="showSkillCards" class="skill-cards-section">
        <SkillCard
          v-for="(skill, index) in skillCards"
          :key="index"
          :title="skill.title"
          :description="skill.description"
          :icon="skill.icon"
          :banner="skill.banner"
          :type="skill.type"
          @click="handleSkillClick(skill)"
        />
      </div>

      <div v-if="showRecommendQuestions" class="recommend-section">
        <RecommendQuestions
          :questions="recommendQuestions"
          @select="handleQuestionSelect"
        />
      </div> -->
    </div>
  </div>
</template>

<script>
import MessageBubble from './MessageBubble.vue'
import SkillCard from './SkillCard.vue'
import RecommendQuestions from './RecommendQuestions.vue'

export default {
  name: 'ChatBody',
  components: {
    MessageBubble,
    SkillCard,
    RecommendQuestions
  },
  props: {
    messages: {
      type: Array,
      default: () => []
    },
    loading: {
      type: Boolean,
      default: false
    },
    showWelcome: {
      type: Boolean,
      default: false
    },
    showSkillCards: {
      type: Boolean,
      default: false
    },
    showRecommendQuestions: {
      type: Boolean,
      default: false
    },
    scrollOffset: {
      type: Number,
      default: 0
    },
    skillCards: {
      type: Array,
      default: () => [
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
      ]
    },
    recommendQuestions: {
      type: Array,
      default: () => [
        'Doubao-Seed-1.6/250615 对比 Doubao-1.5-pro/250115 有哪些优势？',
        '账户已经充值，为什么调用大模型时提示额度用完或欠费？',
        'Doubao API如何上传PDF、PPT、EXCEL文件并解析？',
        '豆包(Doubao) 大模型是否支持联网搜索',
        '如何诊断API的报错信息？'
      ]
    }
  },
  methods: {
    handleSkillClick(skill) {
      this.$emit('skill-click', skill)
    },
    handleQuestionSelect(question) {
      this.$emit('question-select', question)
    }
  }
}
</script>

<style scoped>
.intelligent-assistant-chat {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  background: #fff;
}

.intelligent-assistant-chat-container {
  min-height: 100%;
  padding-bottom: 20px;
}

.chat-loading {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
}

.loading-spinner {
  width: 24px;
  height: 24px;
  border: 2px solid #e5e5e5;
  border-top-color: #409eff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.messages-wrapper {
  padding-top: 12px;
}

.welcome-section {
  display: flex;
  align-items: flex-start;
  padding: 20px;
  gap: 12px;
}

.welcome-avatar img,
.welcome-avatar .assistant-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
}

.welcome-avatar .assistant-avatar {
  fill: #333;
}

.welcome-content h3 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.welcome-content p {
  margin: 0;
  font-size: 14px;
  color: #666;
  line-height: 1.6;
}

.skill-cards-section {
  padding: 0 20px;
  margin-top: 8px;
}

.recommend-section {
  padding: 0 20px 20px;
}
</style>
