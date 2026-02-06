<template>
  <div class="settings-container">
    <el-row>
      <el-col :span="6">
        <el-menu
          :default-active="activeIndex"
          class="el-menu-vertical-demo"
          @select="handleSelect"
        >
          <el-menu-item index="security">
            <i class="el-icon-lock"></i>
            <span slot="title">安全</span>
          </el-menu-item>
          <el-menu-item index="user-management" v-if="isAdmin">
            <i class="el-icon-user"></i>
            <span slot="title">用户管理</span>
          </el-menu-item>
          <el-menu-item index="data-management" v-if="isAdmin">
            <i class="el-icon-date"></i>
            <span slot="title">数据管理</span>
          </el-menu-item>
          <el-menu-item index="interface">
            <i class="el-icon-s-operation"></i>
            <span slot="title">界面管理</span>
          </el-menu-item>
        </el-menu>
      </el-col>
      <el-col :span="18" class="settings-content">
        <router-view></router-view>
      </el-col>
    </el-row>
  </div>
</template>

<script>
export default {
  name: 'Settings',
  data() {
    return {
      activeIndex: 'security'
    }
  },
  computed: {
    isAdmin() {
      return this.$store.state.user.permission_level === 2
    }
  },
  created() {
    // 根据当前路由设置活动菜单
    const path = this.$route.path
    if (path.includes('security')) {
      this.activeIndex = 'security'
    } else if (path.includes('user-management')) {
      this.activeIndex = 'user-management'
    } else if (path.includes('data-management')) {
      this.activeIndex = 'data-management'
    } else if (path.includes('interface')) {
      this.activeIndex = 'interface'
    }
  },
  methods: {
    handleSelect(key, keyPath) {
      if (key === 'security') {
        this.$router.push('/settings/security')
      } else if (key === 'user-management') {
        this.$router.push('/settings/user-management')
      } else if (key === 'data-management') {
        this.$router.push('/settings/data-management')
      } else if (key === 'interface') {
        this.$router.push('/settings/interface')
      }
    }
  }
}
</script>

<style scoped>
.settings-container {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: calc(100vh - 100px);
}

.settings-content {
  background-color: white;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  padding: 20px;
  min-height: calc(100vh - 140px);
}
</style>