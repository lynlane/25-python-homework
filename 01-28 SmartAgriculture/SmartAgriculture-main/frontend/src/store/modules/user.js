/**
 * 用户系统 - 状态管理
 * 文档路径：doc/user_system.md
 * 所属部分：前端实现
 * 功能：管理用户登录状态、权限级别等信息
 */

import {
  login,
  logout,
  getInfo,
  register
} from '@/api/login'
import {
  getToken,
  setToken,
  removeToken
} from '@/utils/auth'
import avatar from '@/assets/images/logo.jpeg'

const user = {
  state: {
    token: getToken(),
    name: '',
    avatar: '',
    roles: [],
    permission_level: 1  // 1-普通用户，2-管理员
  },

  mutations: {
    SET_TOKEN: (state, token) => {
      state.token = token
    },
    SET_NAME: (state, name) => {
      state.name = name
    },
    SET_AVATAR: (state, avatar) => {
      state.avatar = avatar
    },
    SET_ROLES: (state, roles) => {
      state.roles = roles
    },
    SET_PERMISSION_LEVEL: (state, permission_level) => {
      state.permission_level = permission_level
    }
  },

  actions: {
    // 登录
    Login({
      commit
    }, userInfo) {
      const username = userInfo.username.trim()
      return new Promise((resolve, reject) => {
        login(username, userInfo.password).then(response => {
          const tokenStr = response.data.tokenValue
          setToken(tokenStr)
          commit('SET_TOKEN', tokenStr)
          resolve()
        }).catch(error => {
          reject(error)
        })
      })
    },

    // 注册
    Register({
      commit
    }, userInfo) {
      const username = userInfo.username.trim()
      return new Promise((resolve, reject) => {
        register(username, userInfo.password).then(response => {
          resolve(response)
        }).catch(error => {
          reject(error)
        })
      })
    },

    // 获取用户信息
    GetInfo({
      commit,
      state
    }) {
      return new Promise((resolve, reject) => {
        getInfo().then(response => {
          const data = response.data
          if (data.auth && data.auth.length > 0) { // 验证返回的roles是否是一个非空数组
            console.log("GetInfo设置", data.auth)
            commit('SET_ROLES', JSON.stringify(data.auth))
          } else {
            reject('getInfo: roles must be a non-null array !')
          }
          // 设置权限级别
          if (data.permission_level) {
            commit('SET_PERMISSION_LEVEL', data.permission_level)
          }
          commit('SET_NAME', "高风许")
          commit('SET_AVATAR', avatar)
          resolve(response)
        }).catch(error => {
          reject(error)
        })
      })
    },

    // 登出
    LogOut({
      commit,
      state
    }) {
      return new Promise((resolve, reject) => {
        logout().then(() => {
          commit('SET_TOKEN', '')
          commit('SET_ROLES', [])
          removeToken()
          resolve()
        }).catch(error => {
          reject(error)
        })
      })
    },

    // 前端 登出
    FedLogOut({
      commit
    }) {
      return new Promise(resolve => {
        commit('SET_TOKEN', '')
        removeToken()
        resolve()
      })
    }
  }
}

export default user