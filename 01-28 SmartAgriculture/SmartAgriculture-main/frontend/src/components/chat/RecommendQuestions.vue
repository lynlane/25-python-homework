<template>
  <div class="intelligent-assistant-SkillWithRecommend-Recommend-wrapper">
    <p class="recommend-title">您是否想问</p>
    <section class="recommendCon">
      <div 
        v-for="(question, index) in questions" 
        :key="index" 
        class="recommend"
        @click="handleQuestionClick(question)"
      >
        <section class="recommendQuestion">
          <span>{{ question }}</span>
        </section>
        <svg class="recommendIcon" viewBox="0 0 12 12" fill="none" xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" focusable="false" aria-hidden="true">
          <path fill-rule="evenodd" clip-rule="evenodd" d="M3.6746 8.53871C3.44115 8.77217 3.44115 9.15067 3.6746 9.38413L4.09731 9.80684C4.33077 10.0403 4.70928 10.0403 4.94274 9.80684L8.32442 6.42516C8.44177 6.3078 8.50013 6.1538 8.49951 5.99999C8.50013 5.84618 8.44177 5.69217 8.32442 5.57482L4.94273 2.19314C4.70928 1.95968 4.33077 1.95968 4.09731 2.19314L3.6746 2.61585C3.44115 2.84931 3.44115 3.22781 3.6746 3.46127L6.21332 5.99999L3.6746 8.53871Z" fill="currentColor"></path>
        </svg>
      </div>
    </section>
  </div>
</template>

<script>
export default {
  name: 'RecommendQuestions',
  props: {
    questions: {
      type: Array,
      default: () => []
    }
  },
  methods: {
    handleQuestionClick(question) {
      this.$emit('select', question)
    }
  }
}
</script>

<style scoped>
.intelligent-assistant-SkillWithRecommend-Recommend-wrapper {
  padding: 16px 0;
}

.recommend-title {
  color: rgb(66, 70, 78);
  margin-bottom: 8px;
  margin-top: 0px;
  font-size: 14px;
  font-weight: 500;
}

.recommendCon {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.recommend {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  background: #f7f8fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.recommend:hover {
  background: #e8eaed;
}

.recommendQuestion {
  flex: 1;
  min-width: 0;
  padding-right: 8px;
}

.recommendQuestion span {
  font-size: 14px;
  color: #333;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.recommendIcon {
  color: #999;
  flex-shrink: 0;
  margin-left: 8px;
}

.recommend:hover .recommendIcon {
  color: #666;
}
</style>
