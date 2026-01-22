import request from '@/utils/request'

// 获取用户列表
export function getUsers() {
  return request({
    url: '/admin/list',
    method: 'get',
    params: {
      pageNum: 1,
      pageSize: 100 // 获取所有用户
    }
  })
}

// 修改用户权限
export function updatePermission(data) {
  return request({
    url: '/admin/update-permission',
    method: 'put',
    data
  })
}

// 删除用户
export function deleteUser(id) {
  return request({
    url: `/admin/delete/${id}`,
    method: 'delete'
  })
}

// 批准用户注册
export function approveUser(id) {
  return request({
    url: '/admin/approve-user',
    method: 'put',
    data: {
      id
    }
  })
}