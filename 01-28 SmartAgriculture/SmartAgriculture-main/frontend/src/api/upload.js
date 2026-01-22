import request from '@/utils/request'

export function upload(data) {
  return request({
    url: '/upload/rec',
    method: 'post',
    data: data
  })
}