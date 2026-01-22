import request from '@/utils/request'

export function fetchPlantList(params) {
  return request({
    url: '/farmproduct/list',
    method: 'get',
    params: params
  })
}

export function deletePlant(data) {
  return request({
    url: '/farmproduct/delete',
    method: 'post',
    data: data
  })
}

export function createPlant(data) {
  return request({
    url: '/farmproduct/insert',
    method: 'post',
    data: data
  })
}

export function updatePlant(data) {
  return request({
    url: '/farmproduct/update',
    method: 'post',
    data: data
  })
}