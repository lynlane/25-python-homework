/**
 * 用户系统 - API调用
 * 文档路径：doc/user_system.md
 * 所属部分：前端实现
 * 功能：定义用户管理相关API调用函数
 */

import request from '@/utils/request'

export function fetchList(params) {
  // 添加调试信息
  console.log('调用获取用户列表API，参数：', params)
  
  return request({
    url: '/admin/list',
    method: 'get',
    params: params
  })
}

export function deleteAdmin(params) {
  // 添加调试信息
  console.log('调用删除用户API，参数：', params)
  
  return request({
    url: '/admin/delete',
    method: 'delete',
    params: params
  })
}

export function createAdmin(data) {
  // 添加调试信息
  console.log('调用创建用户API，参数：', data)
  
  return request({
    url: '/admin/create',
    method: 'post',
    data: data
  })
}

export function getAdmin(id) {
  // 添加调试信息
  console.log('调用获取用户详情API，参数：', id)
  
  return request({
    url: '/admin/' + id,
    method: 'get',
  })
}

export function updateAdmin(id, data) {
  // 添加调试信息
  console.log('调用更新用户API，ID：', id, '参数：', data)
  
  return request({
    url: '/admin/' + id,
    method: 'put',
    data: data
  })
}

export function updatePermission(data) {
  // 添加调试信息
  console.log('调用更新用户权限API，参数：', data)
  
  return request({
    url: '/admin/update-permission',
    method: 'put',
    data: data
  })
}

// 审核通过用户
export function approveUser(data) {
  // 添加调试信息
  console.log('调用审核通过用户API，参数：', data)
  
  return request({
    url: '/admin/approve-user',
    method: 'put',
    data: data
  })
}

// 拒绝用户
export function rejectUser(data) {
  // 添加调试信息
  console.log('调用拒绝用户API，参数：', data)
  
  return request({
    url: '/admin/reject-user',
    method: 'put',
    data: data
  })
}