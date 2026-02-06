import request from '@/utils/request'

export function scanLog(params) {
  return request({
    url: '/upload/list',
    method: 'get',
    params: params
  })
}


export function deleteLog(data) {
  return request({
    url: '/upload/delete',
    method: 'post',
    data: data
  })
}