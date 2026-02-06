<template>
  <div class="app-wrapper" :class="classObj">
    <sidebar class="sidebar-container"></sidebar>
    <div class="main-container">
      <navbar></navbar>
      <app-main></app-main>
    </div>
    <!-- 对话窗口 -->
    <ChatWindow 
      :visible="chatVisible"
      @update:visible="chatVisible = $event"
    />
    <!-- 对话按钮 -->
    <button 
      class="chat-button" 
      @click="chatVisible = !chatVisible"
      v-if="!chatVisible"
    >
      AI
    </button>
  </div>
</template>

<script>
import { Navbar, Sidebar, AppMain } from './components'
import ResizeMixin from './mixin/ResizeHandler'
import ChatWindow from '@/components/ChatWindow'

export default {
  name: 'layout',
  components: {
    Navbar,
    Sidebar,
    AppMain,
    ChatWindow
  },
  mixins: [ResizeMixin],
  data() {
    return {
      chatVisible: false
    }
  },
  computed: {
    sidebar() {
      return this.$store.state.app.sidebar
    },
    device() {
      return this.$store.state.app.device
    },
    classObj() {
      return {
        hideSidebar: !this.sidebar.opened,
        withoutAnimation: this.sidebar.withoutAnimation,
        mobile: this.device === 'mobile'
      }
    }
  }
}
</script>

<style rel="stylesheet/scss" lang="scss" scoped>
  @import "src/styles/mixin.scss";
  .app-wrapper {
    @include clearfix;
    position: relative;
    height: 100%;
    width: 100%;
  }
  
  .chat-button {
    position: fixed;
    bottom: 20px;
    right: 20px;
    width: 60px;
    height: 60px;
    border-radius: 50%;
    background: white;
    color: #409EFF;
    border: 2px solid #409EFF;
    font-size: 18px;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.15);
    z-index: 999;
    transition: all 0.3s ease;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  
  .chat-button:hover {
    background: #f0f9ff;
    transform: scale(1.1);
    border-color: #66b1ff;
  }
</style>
