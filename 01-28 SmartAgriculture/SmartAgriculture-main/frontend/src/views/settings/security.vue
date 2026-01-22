<template>
  <div class="security-container">
    <h2 class="settings-title">安全设置</h2>
    <el-card class="security-card">
      <el-button type="primary" @click="showAccountPasswordModal">
        <i class="el-icon-edit"></i> 账号和密码
      </el-button>
    </el-card>

    <!-- 账号密码修改弹窗 -->
    <el-drawer
      title="修改账号和密码"
      :visible.sync="drawerVisible"
      direction="rtl"
      :size="'50%'"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入新用户名"></el-input>
        </el-form-item>
        
        <el-divider>修改密码</el-divider>
        
        <el-form-item label="旧密码" prop="oldPassword">
          <el-input type="password" v-model="form.oldPassword" placeholder="请输入旧密码"></el-input>
        </el-form-item>
        
        <el-form-item label="新密码" prop="newPassword">
          <el-input type="password" v-model="form.newPassword" placeholder="请输入新密码"></el-input>
        </el-form-item>
        
        <el-form-item label="确认新密码" prop="confirmPassword">
          <el-input type="password" v-model="form.confirmPassword" placeholder="请再次输入新密码"></el-input>
        </el-form-item>
      </el-form>
      
      <div class="drawer-footer">
        <el-button @click="drawerVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">保存</el-button>
      </div>
    </el-drawer>
  </div>
</template>

<script>
export default {
  name: 'SecuritySettings',
  data() {
    return {
      drawerVisible: false,
      form: {
        username: '',
        oldPassword: '',
        newPassword: '',
        confirmPassword: ''
      },
      rules: {
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' },
          { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
        ],
        oldPassword: [
          { required: true, message: '请输入旧密码', trigger: 'blur' }
        ],
        newPassword: [
          { required: true, message: '请输入新密码', trigger: 'blur' },
          { min: 6, message: '密码长度不能少于 6 个字符', trigger: 'blur' }
        ],
        confirmPassword: [
          { required: true, message: '请确认新密码', trigger: 'blur' },
          {
            validator: (rule, value, callback) => {
              if (value !== this.form.newPassword) {
                callback(new Error('两次输入密码不一致'))
              } else {
                callback()
              }
            },
            trigger: 'blur'
          }
        ]
      }
    }
  },
  created() {
    // 获取当前用户名
    this.form.username = this.$store.state.user.name
  },
  methods: {
    showAccountPasswordModal() {
      this.drawerVisible = true
    },
    submitForm() {
      this.$refs.formRef.validate((valid) => {
        if (valid) {
          // 这里应该调用修改账号密码的API
          this.$message.success('账号密码修改成功')
          this.drawerVisible = false
          this.resetForm()
        } else {
          return false
        }
      })
    },
    resetForm() {
      this.form = {
        username: this.$store.state.user.name,
        oldPassword: '',
        newPassword: '',
        confirmPassword: ''
      }
      this.$refs.formRef.resetFields()
    }
  }
}
</script>

<style scoped>
.security-container {
  padding: 20px;
}

.settings-title {
  font-size: 20px;
  margin-bottom: 20px;
  color: #333;
}

.security-card {
  margin-bottom: 20px;
}

.drawer-footer {
  margin-top: 20px;
  text-align: right;
}
</style>