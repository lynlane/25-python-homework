import request from '@/utils/request'

export function fetchProductionCycleList(data) {
  return request({
    url: '/productcycle/list',
    method: 'post',
    data: data
  })
}

export function deleteProductionCycle(data) {
  return request({
    url: '/productcycle/delete',
    method: 'post',
    data: data
  })
}

export function createProductionCycle(data) {
  return request({
    url: '/productcycle/insert',
    method: 'post',
    data: data
  })
}

export function updateProductionCycle(data) {
  return request({
    url: '/productcycle/update',
    method: 'post',
    data: data
  })
}