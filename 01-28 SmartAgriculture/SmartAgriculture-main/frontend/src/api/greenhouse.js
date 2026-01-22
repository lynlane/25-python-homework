import request from '@/utils/request'

export function fetchGreenhouseList(params) {
  return request({
    url: '/greenhouse/list',
    method: 'get',
    params: params
  })
}

export function deleteGreenhouse(data) {
  return request({
    url: '/greenhouse/delete',
    method: 'post',
    data: data
  })
}

export function createGreenhouse(data) {
  return request({
    url: '/greenhouse/insert',
    method: 'post',
    data: data
  })
}

export function updateGreenhouse(data) {
  return request({
    url: '/greenhouse/update',
    method: 'post',
    data: data
  })
}