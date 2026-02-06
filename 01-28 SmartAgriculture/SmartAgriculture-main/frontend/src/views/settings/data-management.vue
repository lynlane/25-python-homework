<template>
  <div class="data-management-container">
    <h2>数据管理</h2>
    
    <!-- 删除历史数据节 -->
    <el-card class="section-card">
      <div slot="header" class="clearfix">
        <span>删除历史数据</span>
      </div>
      <el-alert
        title="注意"
        type="warning"
        :closable="false"
        show-icon
        style="margin-bottom: 20px"
      >
        此功能将永久删除指定时间范围内的传感器数据，请谨慎操作！
      </el-alert>
      
      <el-form :model="deleteForm" label-width="120px" class="data-form">
        <el-form-item label="种植区选择">
          <el-select v-model="deleteForm.greenhouse_id" placeholder="请选择种植区" style="width: 100%">
            <el-option
              v-for="greenhouse in greenhouses"
              :key="greenhouse.id"
              :label="greenhouse.name"
              :value="greenhouse.id"
            ></el-option>
          </el-select>
        </el-form-item>
        
        <el-form-item label="传感器选择">
          <el-select v-model="deleteForm.sensor_id" placeholder="请选择传感器" style="width: 100%">
            <el-option
              v-for="sensor in sensors"
              :key="sensor.id"
              :label="sensor.name"
              :value="sensor.id"
            ></el-option>
          </el-select>
        </el-form-item>
        
        <el-form-item label="时间范围">
          <el-date-picker
            type="datetimerange"
            align="right"
            unlink-panels
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="yyyy-MM-dd HH:mm"
            value-format="yyyy-MM-dd HH:mm"
            minutes-step="10"
            v-model="deleteForm.timeRange"
            style="width: 100%">
          </el-date-picker>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="clearData" :loading="deleteLoading">清除数据</el-button>
          <el-button @click="resetDeleteForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <!-- 平移历史数据节 -->
    <el-card class="section-card" style="margin-top: 30px">
      <div slot="header" class="clearfix">
        <span>平移历史数据</span>
      </div>
      <el-alert
        title="注意"
        type="warning"
        :closable="false"
        show-icon
        style="margin-bottom: 20px"
      >
        移动历史数据操作直接覆盖目标位置的已有数据，此操作不可恢复，请谨慎操作！
      </el-alert>
      
      <el-form :model="moveForm" label-width="120px" class="data-form">
        <el-form-item label="大棚选择">
          <el-select v-model="moveForm.greenhouse_id" placeholder="请选择大棚" style="width: 100%">
            <el-option
              v-for="greenhouse in greenhouses"
              :key="greenhouse.id"
              :label="greenhouse.name"
              :value="greenhouse.id"
            ></el-option>
          </el-select>
        </el-form-item>
        
        <el-form-item label="传感器选择">
          <el-select v-model="moveForm.sensor_id" placeholder="请选择传感器" style="width: 100%">
            <el-option
              v-for="sensor in sensors"
              :key="sensor.id"
              :label="sensor.name"
              :value="sensor.id"
            ></el-option>
          </el-select>
        </el-form-item>
        
        <el-form-item label="源时间范围">
          <el-date-picker
            type="datetimerange"
            align="right"
            unlink-panels
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="yyyy-MM-dd HH:mm"
            value-format="yyyy-MM-dd HH:mm"
            minutes-step="10"
            v-model="moveForm.sourceTimeRange"
            style="width: 100%">
          </el-date-picker>
        </el-form-item>
        
        <el-form-item label="目标时间范围">
          <el-date-picker
            type="datetimerange"
            align="right"
            unlink-panels
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="yyyy-MM-dd HH:mm"
            value-format="yyyy-MM-dd HH:mm"
            minutes-step="10"
            v-model="moveForm.targetTimeRange"
            style="width: 100%">
          </el-date-picker>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="previewMoveData" :loading="previewLoading">预览</el-button>
          <el-button type="success" @click="executeMoveData" :loading="executeLoading" :disabled="!previewResult">执行</el-button>
          <el-button @click="resetMoveForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <!-- 数据预览图表 -->
    <el-card class="section-card" style="margin-top: 30px" v-if="previewResult">
      <div slot="header" class="clearfix">
        <span>数据预览图表</span>
      </div>
      <div style="display: flex; flex-wrap: wrap; gap: 20px">
        <div v-for="(chartData, key) in previewCharts" :key="key" style="flex: 1; min-width: 300px">
          <h4>{{ getChartTitle(key) }}</h4>
          <ve-line 
            :data="chartData"
            height="300px"
            :settings="{
              xAxis: {
                type: 'time',
                axisLabel: {
                  formatter: '{yyyy}-{MM}-{dd} {HH}:{mm}'
                }
              },
              xField: '日期',
              yField: ['更改前', '更改后'],
              seriesStyle: {
                '更改前': {
                  lineStyle: {
                    width: 1,
                    color: '#999'
                  }
                },
                '更改后': {
                  lineStyle: {
                    width: 1,
                    color: '#ff0000'
                  }
                }
              }
            }"
          ></ve-line>
        </div>
      </div>
    </el-card>
    
    <!-- 操作结果 -->
    <el-card v-if="result" class="result-card" style="margin-top: 30px">
      <div slot="header" class="clearfix">
        <span>操作结果</span>
      </div>
      <div v-if="result.success" class="success-result">
        <i class="el-icon-circle-check success-icon"></i>
        <span>{{ result.message }}</span>
      </div>
      <div v-else class="error-result">
        <i class="el-icon-circle-close error-icon"></i>
        <span>{{ result.message }}</span>
      </div>
    </el-card>
  </div>
</template>

<script>
import { fetchGreenhouseList } from '@/api/greenhouse'
import { fetchSensorList } from '@/api/sensor'
import request from '@/utils/request'

export default {
  name: 'DataManagement',
  data() {
    return {
      // 删除数据表单
      deleteForm: {
        greenhouse_id: '',
        sensor_id: '',
        timeRange: []
      },
      // 移动数据表单
      moveForm: {
        greenhouse_id: '',
        sensor_id: '',
        sourceTimeRange: [],
        targetTimeRange: []
      },
      greenhouses: [],
      sensors: [],
      // 加载状态
      deleteLoading: false,
      previewLoading: false,
      executeLoading: false,
      // 操作结果
      result: null,
      // 预览结果
      previewResult: null,
      // 预览图表数据
      previewCharts: {
        chat1: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat2: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat3: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat4: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat5: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat6: { columns: ['日期', '更改前', '更改后'], rows: [] }
      }
    }
  },
  mounted() {
    this.getGreenhouses()
  },
  watch: {
    // 监听删除表单的大棚选择变化，更新传感器列表
    'deleteForm.greenhouse_id'(newVal) {
      if (newVal) {
        this.getSensors(newVal)
        this.deleteForm.sensor_id = ''
      } else {
        this.sensors = []
        this.deleteForm.sensor_id = ''
      }
    },
    // 监听移动表单的大棚选择变化，更新传感器列表
    'moveForm.greenhouse_id'(newVal) {
      if (newVal) {
        this.getSensors(newVal)
        this.moveForm.sensor_id = ''
      } else {
        this.sensors = []
        this.moveForm.sensor_id = ''
      }
    }
  },
  methods: {
    getGreenhouses() {
      // 获取大棚列表
      fetchGreenhouseList().then(response => {
        if (response.code === 200) {
          this.greenhouses = response.data
        }
      }).catch(error => {
        this.$message.error('获取大棚列表失败')
      })
    },
    
    getSensors(greenhouseId) {
      // 获取指定大棚的传感器列表
      fetchSensorList({ greenhouse_id: greenhouseId }).then(response => {
        if (response.code === 200) {
          this.sensors = response.data
        }
      }).catch(error => {
        this.$message.error('获取传感器列表失败')
      })
    },
    
    // 删除数据
    clearData() {
      // 表单验证
      if (!this.deleteForm.greenhouse_id) {
        this.$message.error('请选择大棚')
        return
      }
      if (!this.deleteForm.sensor_id) {
        this.$message.error('请选择传感器')
        return
      }
      if (!this.deleteForm.timeRange || this.deleteForm.timeRange.length !== 2) {
        this.$message.error('请选择时间范围')
        return
      }
      
      // 确认操作
      this.$confirm('确定要清除所选时间范围内的传感器数据吗？此操作不可恢复！', '警告', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        this.deleteLoading = true
        this.result = null
        
        // 构建请求参数
        const params = {
          greenhouse_id: this.deleteForm.greenhouse_id,
          sensor_id: this.deleteForm.sensor_id,
          start_date: this.deleteForm.timeRange[0],
          end_date: this.deleteForm.timeRange[1]
        }
        
        // 调用后端API
        request({
          url: '/sensordata/clear',
          method: 'post',
          data: params
        }).then(response => {
          if (response.code === 200) {
            this.result = {
              success: true,
              message: response.message
            }
            this.$message.success('数据清除成功')
          } else {
            this.result = {
              success: false,
              message: response.message
            }
            this.$message.error('数据清除失败: ' + response.message)
          }
        }).catch(error => {
          this.result = {
            success: false,
            message: '请求失败: ' + error.message
          }
          this.$message.error('请求失败: ' + error.message)
        }).finally(() => {
          this.deleteLoading = false
        })
      }).catch(() => {
        // 取消操作
      })
    },
    
    // 重置删除表单
    resetDeleteForm() {
      this.deleteForm.greenhouse_id = ''
      this.deleteForm.sensor_id = ''
      this.deleteForm.timeRange = []
      this.sensors = []
      this.result = null
    },
    
    // 预览移动数据
    previewMoveData() {
      // 表单验证
      if (!this.moveForm.greenhouse_id) {
        this.$message.error('请选择大棚')
        return
      }
      if (!this.moveForm.sensor_id) {
        this.$message.error('请选择传感器')
        return
      }
      if (!this.moveForm.sourceTimeRange || this.moveForm.sourceTimeRange.length !== 2) {
        this.$message.error('请选择源时间范围')
        return
      }
      if (!this.moveForm.targetTimeRange || this.moveForm.targetTimeRange.length !== 2) {
        this.$message.error('请选择目标时间范围')
        return
      }
      
      this.previewLoading = true
      this.result = null
      
      // 构建请求参数
      const params = {
        greenhouse_id: this.moveForm.greenhouse_id,
        sensor_id: this.moveForm.sensor_id,
        source_start_date: this.moveForm.sourceTimeRange[0],
        source_end_date: this.moveForm.sourceTimeRange[1],
        target_start_date: this.moveForm.targetTimeRange[0],
        target_end_date: this.moveForm.targetTimeRange[1]
      }
      
      // 调用后端API获取预览数据
      request({
        url: '/sensordata/move/preview',
        method: 'post',
        data: params
      }).then(response => {
        if (response.code === 200) {
          this.previewResult = response.data
          this.previewCharts = this.formatPreviewCharts(response.data.charts)
          this.$message.success('预览生成成功')
        } else {
          this.result = {
            success: false,
            message: response.message
          }
          this.$message.error('预览生成失败: ' + response.message)
        }
      }).catch(error => {
        this.result = {
          success: false,
          message: '请求失败: ' + error.message
        }
        this.$message.error('请求失败: ' + error.message)
      }).finally(() => {
        this.previewLoading = false
      })
    },
    
    // 执行移动数据
    executeMoveData() {
      if (!this.previewResult) {
        this.$message.error('请先预览移动结果')
        return
      }
      
      // 确认操作
      this.$confirm('确定要执行数据移动操作吗？此操作会覆盖目标位置的已有数据，且不可恢复！', '警告', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        this.executeLoading = true
        this.result = null
        
        // 构建请求参数
        const params = {
          greenhouse_id: this.moveForm.greenhouse_id,
          sensor_id: this.moveForm.sensor_id,
          source_start_date: this.moveForm.sourceTimeRange[0],
          source_end_date: this.moveForm.sourceTimeRange[1],
          target_start_date: this.moveForm.targetTimeRange[0],
          target_end_date: this.moveForm.targetTimeRange[1]
        }
        
        // 调用后端API执行移动操作
        request({
          url: '/sensordata/move/execute',
          method: 'post',
          data: params
        }).then(response => {
          if (response.code === 200) {
            this.result = {
              success: true,
              message: response.message
            }
            this.$message.success('数据移动成功')
          } else {
            this.result = {
              success: false,
              message: response.message
            }
            this.$message.error('数据移动失败: ' + response.message)
          }
        }).catch(error => {
          this.result = {
            success: false,
            message: '请求失败: ' + error.message
          }
          this.$message.error('请求失败: ' + error.message)
        }).finally(() => {
          this.executeLoading = false
        })
      }).catch(() => {
        // 取消操作
      })
    },
    
    // 重置移动表单
    resetMoveForm() {
      this.moveForm.greenhouse_id = ''
      this.moveForm.sensor_id = ''
      this.moveForm.sourceTimeRange = []
      this.moveForm.targetTimeRange = []
      this.sensors = []
      this.previewResult = null
      this.previewCharts = {
        chat1: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat2: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat3: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat4: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat5: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat6: { columns: ['日期', '更改前', '更改后'], rows: [] }
      }
      this.result = null
    },
    
    // 格式化预览图表数据
    formatPreviewCharts(chartsData) {
      const formattedCharts = {
        chat1: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat2: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat3: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat4: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat5: { columns: ['日期', '更改前', '更改后'], rows: [] },
        chat6: { columns: ['日期', '更改前', '更改后'], rows: [] }
      }
      
      if (chartsData) {
        Object.keys(chartsData).forEach(key => {
          if (formattedCharts[key]) {
            formattedCharts[key] = chartsData[key]
          }
        })
      }
      
      return formattedCharts
    },
    
    // 获取图表标题
    getChartTitle(key) {
      const titles = {
        chat1: '空气温度',
        chat2: '空气湿度',
        chat3: '二氧化碳浓度',
        chat4: '光照度',
        chat5: '土壤温度',
        chat6: '土壤湿度'
      }
      return titles[key] || key
    }
  }
}
</script>

<style scoped>
.data-management-container {
  padding: 20px;
}

.section-card {
  max-width: 100%;
}

.data-form {
  margin-top: 20px;
  max-width: 600px;
}

.result-card {
  max-width: 600px;
}

.success-result {
  color: #67c23a;
  display: flex;
  align-items: center;
}

.error-result {
  color: #f56c6c;
  display: flex;
  align-items: center;
}

.success-icon,
.error-icon {
  margin-right: 10px;
  font-size: 20px;
}

.clearfix:before,
.clearfix:after {
  display: table;
  content: "";
}

.clearfix:after {
  clear: both;
}

h4 {
  margin-bottom: 10px;
  color: #333;
}
</style>