<template>
  <div class="intelligent-assistant-footer">
    <div class="intelligent-assistant-footer-input-wrapper">
      <div class="intelligent-assistant-footer-top">
        <div class="vcopilot-footer-session-buttons">
          <button 
            class="vcopilot-footer-session-buttons-button"
            :class="{ 'vcopilot-footer-session-buttons-button-disabled': !canNewChat }"
            @click="handleNewChat"
            :disabled="!canNewChat"
          >
            <svg width="17" height="17" viewBox="0 0 17 17" fill="none" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <linearGradient id="paint0_linear_newchat" x1="2.16431" y1="27.6502" x2="22.99" y2="23.1703" gradientUnits="userSpaceOnUse">
                  <stop offset="0.1" stop-color="#3B91FF"></stop>
                  <stop offset="0.5" stop-color="#0D5EFF"></stop>
                  <stop offset="0.85" stop-color="#C069FF"></stop>
                </linearGradient>
              </defs>
              <path d="M5.83097 8.51016C5.83097 8.17879 6.0996 7.91016 6.43097 7.91016H8.16431V6.17682C8.16431 5.84545 8.43294 5.57682 8.76431 5.57682C9.09568 5.57682 9.36431 5.84545 9.36431 6.17682V7.91016H11.0976C11.429 7.91016 11.6976 8.17879 11.6976 8.51016C11.6976 8.84153 11.429 9.11016 11.0976 9.11016H9.36431V10.8435C9.36431 11.1749 9.09568 11.4435 8.76431 11.4435C8.43294 11.4435 8.16431 11.1749 8.16431 10.8435V9.11016H6.43097C6.0996 9.11016 5.83097 8.84153 5.83097 8.51016Z" fill="url(#paint0_linear_newchat)"></path>
              <path fill-rule="evenodd" clip-rule="evenodd" d="M8.76196 1.91016C9.75491 1.90947 10.7352 2.13299 11.6298 2.56404C12.5244 2.99513 13.3102 3.62267 13.9286 4.39985C14.5471 5.17702 14.9821 6.0838 15.2014 7.05258C15.4207 8.02136 15.4186 9.02715 15.1952 9.99499C14.9718 10.9628 14.5329 11.8678 13.9112 12.6423C13.2895 13.4169 12.501 14.0411 11.6046 14.4683C10.7081 14.8956 9.72677 15.115 8.73375 15.1101C7.80774 15.1055 6.89385 14.906 6.05126 14.5254L2.87111 15.1006C2.65861 15.139 2.44185 15.0603 2.30354 14.8945C2.16523 14.7286 2.1267 14.5012 2.20266 14.2991L3.10367 11.9014C2.5457 10.9695 2.22545 9.91268 2.17358 8.82445C2.11675 7.63197 2.38432 6.44639 2.94781 5.39398C3.5113 4.34157 4.34962 3.46174 5.37349 2.84823C6.39728 2.23477 7.56852 1.91056 8.76196 1.91016ZM11.1089 3.64509C10.377 3.29242 9.57493 3.10957 8.76257 3.11016C7.7862 3.11045 6.82792 3.37567 5.99028 3.87758C5.15265 4.3795 4.46676 5.09933 4.00571 5.96041C3.54466 6.8215 3.32572 7.79158 3.37222 8.76733C3.41872 9.74307 3.72893 10.6879 4.26977 11.5012C4.37657 11.6618 4.39966 11.864 4.33181 12.0445L3.69786 13.7316L6.02617 13.3104C6.15194 13.2877 6.28168 13.3057 6.39649 13.3618C7.12638 13.7186 7.92735 13.9061 8.7397 13.9101C9.55206 13.9141 10.3549 13.7347 11.0882 13.3851C11.8216 13.0355 12.4667 12.5249 12.9754 11.8912C13.4842 11.2576 13.8442 10.4963 14.0257 9.67406C14.2072 8.85178 14.2051 7.99107 14.0196 7.16954C13.8341 6.34802 13.4703 5.58815 12.9587 4.95612C12.447 4.32409 11.7997 3.81495 11.0626 3.46656C11.0784 3.52938 11.0942 3.59211 11.1089 3.64509Z" fill="url(#paint1_linear_newchat)"></path>
              <linearGradient id="paint1_linear_newchat" x1="2.16431" y1="27.6502" x2="22.99" y2="23.1703" gradientUnits="userSpaceOnUse">
                <stop offset="0.1" stop-color="#3B91FF"></stop>
                <stop offset="0.5" stop-color="#0D5EFF"></stop>
                <stop offset="0.85" stop-color="#C069FF"></stop>
              </linearGradient>
            </svg>
          </button>
        </div>
        <!-- <div class="intelligent-assistant-footer-skills-wrapper">
        <div class="intelligent-assistant-footer-skills-row">
          <div class="intelligent-assistant-skills">
            <button 
              v-for="skill in skills" 
              :key="skill.id"
              class="vcopilot__button vcopilot__button-outline vcopilot__button-shape-square skill-btn"
              @click="handleSkillClick(skill)"
            >
              <img 
                v-if="skill.icon" 
                :src="skill.icon" 
                class="intelligent-assistant-skills-skill-icon"
                :alt="skill.name"
              >
              <span>{{ skill.name }}</span>
            </button>
          </div>
        </div>
      </div> -->
      </div>
      
      <div class="intelligent-assistant-footer-input">
        <div id="footer" class="intelligent-assistant-user-input" tabindex="11">
          <div class="intelligent-assistant-user-input-container intelligent-assistant-user-input-container-multiline">
            <div class="intelligent-assistant-user-input-quote-input-wrapper">
              <div class="intelligent-assistant-user-input-quote-input">
                <div id="vcopilot-footer-input-slot"></div>
                <div id="vcopilot-footer-tool-input"></div>
                <div class="intelligent-assistant-user-input-textarea" data-shoots-type="USER_INPUT">
                  <textarea
                    class="intelligent-assistant-user-input-textarea-input"
                    :placeholder="placeholder"
                    :maxlength="maxLength"
                    v-model="inputMessage"
                    @keydown.enter.exact="handleEnter"
                    @focus="handleFocus"
                    ref="textarea"
                  ></textarea>
                </div>
              </div>
            </div>
            <div class="intelligent-assistant-user-input-actions">
              <!-- <div class="vcopilot-footer-input-tools">
                <div>
                  <button 
                    class="vcopilot__button vcopilot__button-outline vcopilot__button-shape-square vcopilot-footer-input-tools-tool-btn"
                    @click="handleImageUpload"
                    :disabled="uploading"
                  >
                    <svg viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" focusable="false" aria-hidden="true">
                      <g clip-path="url(#clip0_footer_tool)">
                        <path d="M8.00577 8.5263C7.90163 8.1814 8.23558 7.86598 8.57413 7.98919L12.7704 9.51653C13.1513 9.65551 13.1546 10.1933 12.7753 10.3368L11.8935 10.6699C11.7739 10.7151 11.7407 10.8686 11.8319 10.9579L13.3944 12.4824C13.5703 12.6539 13.57 12.9356 13.3944 13.1074L13.245 13.2538C13.0753 13.4195 12.8047 13.4202 12.6347 13.2548C12.2365 12.867 11.5205 12.1693 10.9286 11.5917C10.843 11.5082 10.7003 11.5328 10.6483 11.6406L10.0898 12.8007C9.9168 13.1602 9.39286 13.1199 9.27725 12.7382L8.00577 8.5263ZM3.31241 10.3124C3.55403 10.3124 3.74991 10.5083 3.74991 10.7499V12.4999H5.49991C5.74153 12.4999 5.93741 12.6958 5.93741 12.9374C5.93737 13.179 5.74151 13.3749 5.49991 13.3749H3.31241C3.07081 13.3749 2.87495 13.179 2.87491 12.9374V10.7499C2.87491 10.5083 3.07079 10.3124 3.31241 10.3124ZM12.9374 2.87493C13.179 2.87493 13.3749 3.07081 13.3749 3.31243V5.49993C13.3749 5.74152 13.179 5.93743 12.9374 5.93743C12.6958 5.93743 12.5 5.74152 12.4999 5.49993V3.74993H10.7499C10.5083 3.74993 10.3125 3.55402 10.3124 3.31243C10.3124 3.07081 10.5083 2.87493 10.7499 2.87493H12.9374ZM3.45401 2.2265C3.5319 1.92556 3.95854 1.9241 4.038 2.22454L4.1171 2.52337C4.22809 2.94368 4.55613 3.27182 4.97647 3.38275L5.2753 3.46185C5.57553 3.54145 5.57421 3.96796 5.27335 4.04583L4.98038 4.122C4.55747 4.23146 4.22661 4.56095 4.11514 4.98333L4.038 5.27532C3.95842 5.57559 3.53189 5.57425 3.45401 5.27337L3.37979 4.98724C3.26982 4.56234 2.9375 4.23002 2.51261 4.12005L2.22647 4.04583C1.92555 3.96794 1.92412 3.54134 2.22452 3.46185L2.51651 3.3847C2.93889 3.27323 3.26838 2.94237 3.37784 2.51946L3.45401 2.2265Z" fill="currentColor"></path>
                      </g>
                      <defs>
                        <clipPath id="clip0_footer_tool">
                          <rect width="16" height="16" fill="white"></rect>
                        </clipPath>
                      </defs>
                    </svg>
                  </button>
                  <input 
                    type="file" 
                    ref="fileInput" 
                    accept="image/*" 
                    style="display: none" 
                    @change="handleFileSelect"
                  >
                </div>
              </div> -->
              <div 
                class="intelligent-assistant-sendbutton intelligent-assistant-user-input-messagebutton-large"
                :class="{ 'intelligent-assistant-sendbutton-disabled': !canSend }"
              >
                <button 
                  class="vcopilot__button vcopilot__button-text vcopilot__button-shape-square vcopilot__button-iconOnly send-btn"
                  :disabled="!canSend"
                  @click="sendMessage"
                >
                  <svg width="17" height="17" viewBox="0 0 17 17" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path fill-rule="evenodd" clip-rule="evenodd" d="M0.643066 1.01277V5.88777L0.645969 5.95371C0.661387 6.12845 0.737712 6.29307 0.862736 6.4181L2.95741 8.51277L0.862736 10.6074L0.818159 10.6561C0.7055 10.7906 0.643066 10.961 0.643066 11.1378V16.0128L0.645063 16.0689C0.683409 16.6042 1.26665 16.9337 1.7497 16.6726L15.6247 9.17255L15.6771 9.14159C16.1486 8.8377 16.1311 8.12672 15.6247 7.85299L1.7497 0.352989L1.6994 0.328068C1.21021 0.107229 0.643066 0.463665 0.643066 1.01277ZM2.95741 8.51277L2.20852 9.26172H7.76813C7.97524 9.26172 8.14313 9.09383 8.14313 8.88672V8.13672C8.14313 7.92961 7.97524 7.76172 7.76813 7.76172H2.20642L2.95741 8.51277Z" fill="currentColor"></path>
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ChatFooter',
  props: {
    placeholder: {
      type: String,
      default: '请将您遇到的问题告诉我'
    },
    maxLength: {
      type: Number,
      default: 2000
    },
    skills: {
      type: Array,
      default: () => [
        {
          id: 1,
          name: '知识问答',
          icon: 'https://eps-common-public.tos-cn-beijing.volces.com/eps-knowledge-sys/resource/agent_skill/1/Footer%E6%8A%80%E8%83%BDicon-%E7%9F%A5%E8%AF%86%E9%97%AE%E7%AD%94.png'
        }
      ]
    },
    canSend: {
      type: Boolean,
      default: false
    },
    canNewChat: {
      type: Boolean,
      default: true
    }
  },
  data() {
    return {
      inputMessage: '',
      uploading: false
    }
  },
  methods: {
    handleEnter(e) {
      if (!e.shiftKey) {
        e.preventDefault()
        this.sendMessage()
      }
    },
    handleFocus() {
      this.$emit('focus')
    },
    handleSkillClick(skill) {
      this.$emit('skill-click', skill)
    },
    handleNewChat() {
      if (this.canNewChat) {
        this.$emit('new-chat')
      }
    },
    sendMessage() {
      if (this.canSend && this.inputMessage.trim()) {
        this.$emit('send', this.inputMessage.trim())
        this.inputMessage = ''
      }
    },
    handleImageUpload() {
      this.$refs.fileInput.click()
    },
    handleFileSelect(event) {
      const file = event.target.files[0]
      if (file) {
        this.$emit('image-upload', file)
        event.target.value = ''
      }
    },
    focusInput() {
      this.$refs.textarea?.focus()
    }
  },
  watch: {
    inputMessage(val) {
      this.$emit('input-change', val)
    }
  }
}
</script>

<style scoped>
.intelligent-assistant-footer {
  border-top: 1px solid #e5e5e5;
  background: #fff;
}

.intelligent-assistant-footer-input-wrapper {
  padding: 12px 16px;
}

.intelligent-assistant-footer-skills-wrapper {
  margin-bottom: 8px;
}

.intelligent-assistant-footer-skills-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.intelligent-assistant-skills {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.vcopilot__button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  outline: none;
  cursor: pointer;
  border: 1px solid #d9d9d9;
  background: #fff;
  padding: 0;
  font-size: 12px;
  line-height: 1;
  transition: all 0.2s ease;
  border-radius: 4px;
}

.vcopilot__button-outline {
  background: #fff;
}

.vcopilot__button-shape-square {
  border-radius: 4px;
}

.skill-btn {
  height: 28px;
  padding: 0 12px;
  color: #333;
}

.skill-btn:hover {
  border-color: #409eff;
  color: #409eff;
}

.intelligent-assistant-skills-skill-icon {
  width: 16px;
  height: 16px;
  margin-right: 6px;
  object-fit: contain;
}

.vcopilot-footer-session-buttons {
  display: flex;
  align-items: center;
  margin-left: auto;
}

.vcopilot-footer-session-buttons-button {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  cursor: pointer;
  border-radius: 50%;
  transition: all 0.2s ease;
}

.vcopilot-footer-session-buttons-button:hover:not(:disabled) {
  background: #f5f5f5;
}

.vcopilot-footer-session-buttons-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.vcopilot-footer-session-buttons-button svg {
  width: 17px;
  height: 17px;
}

.intelligent-assistant-footer-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.intelligent-assistant-footer-input {
  display: flex;
  align-items: flex-end;
  gap: 8px;
}

.intelligent-assistant-input-suggest {
  display: none;
}

.intelligent-assistant-user-input-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.intelligent-assistant-user-input {
  flex: 1;
  background: #f7f8fa;
  border-radius: 8px;
  padding: 8px 12px;
}

.intelligent-assistant-user-input-container {
  display: flex;
  align-items: flex-end;
  gap: 8px;
}

.intelligent-assistant-user-input-quote-input-wrapper {
  flex: 1;
  min-width: 0;
}

.intelligent-assistant-user-input-quote-input {
  display: flex;
  flex-direction: column;
}

#vcopilot-footer-input-slot,
#vcopilot-footer-tool-input {
  display: none;
}

.intelligent-assistant-user-input-textarea {
  width: 100%;
}

.intelligent-assistant-user-input-textarea-input {
  width: 100%;
  min-height: 44px;
  max-height: 120px;
  border: none;
  background: transparent;
  outline: none;
  resize: none;
  font-size: 14px;
  line-height: 1.5;
  color: #333;
  font-family: inherit;
  padding: 0;
}

.intelligent-assistant-user-input-textarea-input::placeholder {
  color: #999;
}

.intelligent-assistant-sendbutton {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.intelligent-assistant-user-input-messagebutton-large {
  flex-shrink: 0;
}

.send-btn {
  width: 24px;
  height: 24px;
  color: #409eff;
}

.send-btn:disabled {
  color: #ccc;
  cursor: not-allowed;
}

.send-btn:not(:disabled):hover {
  background: #e6f1fc;
}

.send-btn svg {
  width: 17px;
  height: 17px;
}

.intelligent-assistant-sendbutton-disabled .send-btn {
  color: #ccc;
}

.vcopilot-footer-input-tools {
  display: flex;
  align-items: center;
  gap: 4px;
}

.vcopilot-footer-input-tools-tool-btn {
  width: 24px;
  height: 24px;
  color: #999;
}

.vcopilot-footer-input-tools-tool-btn:hover:not(:disabled) {
  color: #666;
  border-color: #999;
}

.vcopilot-footer-input-tools-tool-btn svg {
  width: 16px;
  height: 16px;
}
</style>
