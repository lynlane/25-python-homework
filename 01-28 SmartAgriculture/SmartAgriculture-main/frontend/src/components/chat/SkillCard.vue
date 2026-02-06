<template>
  <div 
    :class="['intelligent-assistant-SkillWithRecommend-SkillCard', cardClass]"
    @click="handleClick"
  >
    <aside class="rightSide">
      <img v-if="icon" class="skillIcon" :src="icon" :alt="title">
      <div class="textCon">
        <p class="title">
          <span>{{ title }}</span>
        </p>
        <p class="description">{{ description }}</p>
      </div>
    </aside>
    <aside v-if="banner" class="leftSide">
      <img class="skillBanner" :src="banner" alt="skill banner">
    </aside>
  </div>
</template>

<script>
export default {
  name: 'SkillCard',
  props: {
    title: {
      type: String,
      default: ''
    },
    description: {
      type: String,
      default: ''
    },
    icon: {
      type: String,
      default: ''
    },
    banner: {
      type: String,
      default: null
    },
    type: {
      type: String,
      default: 'normal',
      validator: (value) => ['primary', 'normal'].includes(value)
    }
  },
  computed: {
    cardClass() {
      return this.type === 'primary' 
        ? 'intelligent-assistant-SkillWithRecommend-SkillCard-primary'
        : 'intelligent-assistant-SkillWithRecommend-SkillCard-normal'
    }
  },
  methods: {
    handleClick() {
      this.$emit('click', {
        title: this.title,
        description: this.description,
        type: this.type
      })
    }
  }
}
</script>

<style scoped>
.intelligent-assistant-SkillWithRecommend-SkillCard {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
  overflow: hidden;
}

.intelligent-assistant-SkillWithRecommend-SkillCard:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.intelligent-assistant-SkillWithRecommend-SkillCard-primary {
  border: 1px solid #e8e8e8;
  margin-bottom: 12px;
}

.intelligent-assistant-SkillWithRecommend-SkillCard-normal {
  border: 1px solid #e8e8e8;
}

.rightSide {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  gap: 12px;
  flex: 1;
  min-width: 0;
}

.skillIcon {
  width: 40px;
  height: 40px;
  object-fit: contain;
  flex-shrink: 0;
}

.textCon {
  flex: 1;
  min-width: 0;
}

.textCon .title {
  margin: 0 0 4px 0;
  font-size: 15px;
  font-weight: 600;
  color: #1a1a1a;
  line-height: 1.4;
}

.textCon .description {
  margin: 0;
  font-size: 13px;
  color: #666;
  line-height: 1.4;
}

.leftSide {
  width: 80px;
  height: 100%;
  flex-shrink: 0;
}

.skillBanner {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.intelligent-assistant-SkillWithRecommend-SkillCard-primary .leftSide {
  min-height: 80px;
}
</style>
