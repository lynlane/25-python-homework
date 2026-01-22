import request from '@/utils/request'

export function fetchQuestionList(params) {
  return request({
    url: '/',
    method: 'get',
    params: params
  })
}