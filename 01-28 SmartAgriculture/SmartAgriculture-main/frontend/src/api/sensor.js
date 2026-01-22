import request from '@/utils/request'

export function fetchSensorList(params) {
  return request({
    url: '/sensor/list',
    method: 'get',
    params: params
  })
}

export function deleteSensor(data) {
  return request({
    url: '/sensor/delete',
    method: 'post',
    data: data
  })
}

export function createSensor(data) {
  return request({
    url: '/sensor/insert',
    method: 'post',
    data: data
  })
}

export function updateSensor(data) {
  return request({
    url: '/sensor/update',
    method: 'post',
    data: data
  })
}

export function fetchTypeList(params) {
  return request({
    url: '/sensor/listtype',
    method: 'get',
    params: params
  })
}
