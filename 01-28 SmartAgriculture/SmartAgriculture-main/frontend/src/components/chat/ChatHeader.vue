<template>
  <div class="intelligent-assistant-header">
    <div class="intelligent-assistant-header-title">
      <svg-icon 
        icon-class="example" 
        class="vcopilot-avatar vcopilot-avatar-circle vcopilot-avatar-md assistant-avatar"
      />
      <div class="intelligent-assistant-header-title-text">{{ title }}</div>
    </div>
    <div class="intelligent-assistant-header-right">
      <button class="vcopilot__button vcopilot__button-text vcopilot__button-shape-square vcopilot__button-iconOnly header-close-btn" @click="handleClose">
        <svg viewBox="0 0 16 17" fill="none" xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" focusable="false" aria-hidden="true">
          <path fill-rule="evenodd" clip-rule="evenodd" d="M2.81456 14.3213C2.96929 14.476 3.22016 14.476 3.37489 14.3213L8.00077 9.69537L12.6284 14.323C12.7831 14.4777 13.034 14.4777 13.1887 14.323L13.719 13.7927C13.8737 13.638 13.8737 13.3872 13.719 13.2324L9.09134 8.6048L13.7202 3.9759C13.875 3.82117 13.875 3.57031 13.7202 3.41558L13.19 2.88533C13.0353 2.7306 12.7844 2.7306 12.6297 2.88533L8.00077 7.51424L3.37361 2.88707C3.21888 2.73234 2.96801 2.73234 2.81328 2.88707L2.28304 3.41732C2.12831 3.57205 2.12831 3.82291 2.28304 3.97764L6.9102 8.6048L2.28432 13.2307C2.12959 13.3854 2.12959 13.6363 2.28432 13.791L2.81456 14.3213Z" fill="currentColor"></path>
        </svg>
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ChatHeader',
  props: {
    title: {
      type: String,
      default: '果园助手'
    }
  },
  methods: {
    handleClose() {
      this.$emit('close')
    }
  }
}
</script>

<style scoped>
.intelligent-assistant-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  border-bottom: 1px solid #e5e5e5;
  background: #fff;
}

.intelligent-assistant-header-title {
  display: flex;
  align-items: center;
  gap: 10px;
}

.vcopilot-avatar {
  display: inline-block;
  vertical-align: middle;
}

.vcopilot-avatar-circle {
  border-radius: 50%;
}

.vcopilot-avatar-md {
  width: 32px;
  height: 32px;
}

.vcopilot-avatar img,
.vcopilot-avatar .assistant-avatar {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
}

.vcopilot-avatar .assistant-avatar {
  fill: #333;
}

.intelligent-assistant-header-title-text {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.intelligent-assistant-header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.vcopilot__button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  outline: none;
  cursor: pointer;
  border: none;
  background: transparent;
  padding: 0;
  font-size: 14px;
  line-height: 1;
  transition: all 0.2s ease;
}

.vcopilot__button-text {
  color: #666;
}

.vcopilot__button-shape-square {
  border-radius: 4px;
}

.vcopilot__button-iconOnly {
  width: 24px;
  height: 24px;
}

.header-close-btn {
  width: 24px;
  height: 24px;
}

.header-close-btn:hover {
  background: #f5f5f5;
  color: #333;
}

.header-close-btn svg {
  width: 16px;
  height: 16px;
}
</style>
