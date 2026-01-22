<template>
  <div>
    <el-card class="login-form-layout">
      <el-form
        autocomplete="on"
        :model="registerForm"
        :rules="registerRules"
        ref="registerForm"
        label-position="left"
      >
        <div style="text-align: center">
          <svg-icon
            icon-class="login-mall"
            style="width: 56px;height: 56px;color: #409EFF"
          ></svg-icon>
        </div>
        <h2 class="login-title color-main">taxGPT</h2>
        <el-form-item prop="username">
          <el-input
            name="username"
            type="text"
            v-model="registerForm.username"
            autocomplete="on"
            placeholder="请输入用户名"
          >
            <span slot="prefix">
              <svg-icon icon-class="user" class="color-main"></svg-icon>
            </span>
          </el-input>
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            name="password"
            :type="pwdType"
            @keyup.enter.native="handleRegister"
            v-model="registerForm.password"
            autocomplete="on"
            placeholder="请输入密码"
          >
            <span slot="prefix">
              <svg-icon icon-class="password" class="color-main"></svg-icon>
            </span>
            <span slot="suffix" @click="showPwd">
              <svg-icon icon-class="eye" class="color-main"></svg-icon>
            </span>
          </el-input>
        </el-form-item>
        <el-form-item style="margin-bottom: 60px;text-align: center">
          <el-button
            style="width: 45%"
            type="primary"
            :loading="loading"
            @click.native.prevent="handleRegister"
            >注册</el-button
          >
        </el-form-item>
        <div style="text-align: center; margin-top: -40px;">
          <span>已有账号？</span>
          <a @click="goToLogin" style="color: #409EFF; cursor: pointer;">登录</a>
        </div>
      </el-form>
    </el-card>
    <img :src="login_center_bg" class="login-center-layout" />
  </div>
</template>

<script>
import { isvalidUsername } from "@/utils/validate";
import login_center_bg from "@/assets/images/login_center_bg.png";

export default {
  name: "register",
  data() {
    const validateUsername = (rule, value, callback) => {
      if (!isvalidUsername(value)) {
        callback(new Error("请输入正确的用户名"));
      } else {
        callback();
      }
    };
    const validatePass = (rule, value, callback) => {
      if (value.length < 3) {
        callback(new Error("密码不能小于3位"));
      } else {
        callback();
      }
    };
    return {
      registerForm: {
        username: "",
        password: ""
      },
      registerRules: {
        username: [
          { required: true, trigger: "blur", validator: validateUsername }
        ],
        password: [{ required: true, trigger: "blur", validator: validatePass }]
      },
      loading: false,
      pwdType: "password",
      login_center_bg
    };
  },
  methods: {
    showPwd() {
      if (this.pwdType === "password") {
        this.pwdType = "";
      } else {
        this.pwdType = "password";
      }
    },
    handleRegister() {
      this.$refs.registerForm.validate(valid => {
        if (valid) {
          // 添加调试信息
          console.log('注册表单验证通过，准备提交注册请求')
          console.log('注册请求参数：', this.registerForm)
          
          this.loading = true;
          this.$store
            .dispatch("Register", this.registerForm)
            .then(() => {
              // 添加调试信息
              console.log('注册成功，显示提示信息')
              
              this.loading = false;
              this.$message({
                message: '注册成功，请等待管理员审核',
                type: 'success'
              });
              // 注册成功后跳转到登录页
              this.$router.push({ path: "/login" });
            })
            .catch(err => {
              // 添加调试信息
              console.error('注册失败：', err)
              
              this.loading = false;
              this.$message.error(err.msg || '注册失败');
            });
        } else {
          // 添加调试信息
          console.log('注册表单验证失败')
          
          console.log("参数验证不合法！");
          return false;
        }
      });
    },
    goToLogin() {
      this.$router.push({ path: "/login" });
    }
  }
};
</script>

<style scoped>
.login-form-layout {
  position: absolute;
  left: 0;
  right: 0;
  width: 360px;
  margin: 140px auto;
  border-top: 10px solid #409eff;
}

.login-title {
  text-align: center;
}

.login-center-layout {
  background: #409eff;
  width: auto;
  height: auto;
  max-width: 100%;
  max-height: 100%;
  margin-top: 200px;
}
</style>
