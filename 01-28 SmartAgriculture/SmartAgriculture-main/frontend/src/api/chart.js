import request from '@/utils/request'

export function getChartList(data) {
  return request({
    url: '/sensordata/history',
    method: 'post',
    data: data
  })
}

export function getChartListRealtime(data) {
  return request({
    url: '/sensordata/realtime',
    method: 'post',
    data: data
  })
}

export function stopChartListRealtime(data) {
  return request({
    url: '/sensordata/stop',
    method: 'post',
    data: data
  })
}

export function getPredictData(data) {
  return request({
    url: '/sensordata/predict',
    method: 'post',
    data: data
  })
}