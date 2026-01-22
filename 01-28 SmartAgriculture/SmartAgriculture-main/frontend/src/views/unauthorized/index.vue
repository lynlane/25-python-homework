<template>
  <div class="unauthorized-container">
    <div class="unauthorized-content">
      <h1>请先登录</h1>
      <p>您尚未登录，<span class="countdown">{{ countdown }}s</span>后将自动跳转</p>
      <p><a href="#" @click.prevent="redirectToLogin">跳转</a></p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Unauthorized',
  data() {
    return {
      countdown: 3
    }
  },
  created() {
    // 添加调试信息
    console.log('未登录提示页面已加载')
    
    // 启动倒计时
    this.startCountdown()
  },
  methods: {
    startCountdown() {
      // 添加调试信息
      console.log('启动倒计时，初始值：', this.countdown)
      
      const timer = setInterval(() => {
        this.countdown--
        
        // 添加调试信息
        console.log('倒计时更新：', this.countdown)
        
        if (this.countdown <= 0) {
          clearInterval(timer)
          // 添加调试信息
          console.log('倒计时结束，跳转到登录页')
          this.redirectToLogin()
        }
      }, 1000)
    },
    redirectToLogin() {
      // 添加调试信息
      console.log('跳转到登录页')
      this.$router.push('/login')
    }
  }
}
</script>

<style scoped>
.unauthorized-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #f5f7fa;
}

.unauthorized-content {
  text-align: center;
  padding: 40px;
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

h1 {
  color: #409eff;
  margin-bottom: 20px;
}

p {
  margin: 10px 0;
  color: #606266;
}

.countdown {
  color: #f56c6c;
  font-weight: bold;
}

a {
  color: #409eff;
  text-decoration: none;
}

a:hover {
  text-decoration: underline;
}
</style>
