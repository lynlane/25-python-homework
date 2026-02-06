<template>
  <div class="interface-settings">
    <h2>界面管理</h2>
    
    <!-- 平滑算法设置 -->
    <el-card class="setting-card">
      <template slot="header">
        <div class="card-header">
          <span>平滑算法</span>
          <span class="card-desc">选择在首页大屏显示的平滑算法</span>
        </div>
      </template>
      <div class="algorithm-settings">
        <el-table
          :data="sortableAlgorithms"
          style="width: 100%"
          border
          row-key="value"
          :default-expand-all="false"
          :expand-row-keys="[]"
          :tree-props="{children: 'children', hasChildren: 'hasChildren'}"
          v-loading="false"
          element-loading-text="加载中..."
          @selection-change="handleSelectionChange"
        >
          <el-table-column type="selection" width="55" />
          <el-table-column prop="label" label="算法名称" width="180" />
          <el-table-column prop="value" label="算法值" width="200" />
          <el-table-column label="操作" width="100">
            <template slot-scope="scope">
              <el-button type="text" size="small" @click="moveUp(scope.row)" :disabled="scope.$index === 0">上移</el-button>
              <el-button type="text" size="small" @click="moveDown(scope.row)" :disabled="scope.$index === sortableAlgorithms.length - 1">下移</el-button>
            </template>
          </el-table-column>
        </el-table>
        <div class="sort-tip">
          <el-alert
            title="提示"
            type="info"
            :closable="false"
            show-icon
          >
            <div slot="description">
              <p>1. 勾选算法前的复选框来选择在首页大屏显示的算法</p>
              <p>2. 点击"上移"或"下移"按钮来调整算法在首页大屏中的显示顺序</p>
            </div>
          </el-alert>
        </div>
      </div>
    </el-card>
    
    <!-- 预测模型设置 -->
    <el-card class="setting-card">
      <template slot="header">
        <div class="card-header">
          <span>预测模型</span>
          <span class="card-desc">设置预测模型的显示和默认行为</span>
        </div>
      </template>
      <div class="prediction-settings">
        <el-form :model="predictionSettings">
          <el-form-item label="是否允许启用预测模型">
            <el-switch 
              v-model="predictionSettings.allowPrediction" 
              active-text="允许" 
              inactive-text="禁止"
              @change="savePredictionSettings"
            >
            </el-switch>
          </el-form-item>
          <el-form-item label="默认显示预测">
            <el-switch 
              v-model="predictionSettings.defaultShowPrediction" 
              :disabled="!predictionSettings.allowPrediction"
              active-text="显示" 
              inactive-text="隐藏"
              @change="savePredictionSettings"
            >
            </el-switch>
          </el-form-item>
        </el-form>
      </div>
    </el-card>
  </div>
</template>

<script>
export default {
  name: 'InterfaceSettings',
  data() {
    return {
      // 可用的平滑算法列表
      availableAlgorithms: [
        { label: '中位滤波', value: 'median' },
        { label: '移动平均', value: 'moving_average' },
        { label: '指数平滑', value: 'exponential' },
        { label: '高斯滤波', value: 'gaussian' },
        { label: '低通滤波', value: 'low_pass' },
        { label: '卡尔曼滤波', value: 'kalman' },
        { label: '双边滤波', value: 'bilateral' },
        { label: '小波去噪', value: 'wavelet' },
        { label: '加权移动平均', value: 'weighted_moving_average' }
      ],
      // 选中的算法
      selectedAlgorithms: [],
      // 算法排序顺序
      algorithmOrder: [],
      // 预测模型设置
      predictionSettings: {
        allowPrediction: true,
        defaultShowPrediction: false
      }
    }
  },
  computed: {
    // 可排序的算法列表
    sortableAlgorithms() {
      // 如果有排序顺序，按照排序顺序排列
      if (this.algorithmOrder.length > 0) {
        return this.algorithmOrder.map(value => {
          return this.availableAlgorithms.find(alg => alg.value === value);
        }).filter(Boolean);
      }
      // 否则按照默认顺序排列
      return this.availableAlgorithms;
    }
  },
  created() {
    this.loadSettings()
  },
  methods: {
    // 加载设置
    loadSettings() {
      // 从localStorage加载设置
      const savedAlgorithms = localStorage.getItem('interface.algorithms')
      if (savedAlgorithms) {
        this.selectedAlgorithms = JSON.parse(savedAlgorithms)
      } else {
        // 默认选择所有算法
        this.selectedAlgorithms = this.availableAlgorithms.map(alg => alg.value)
      }
      
      // 加载算法排序顺序
      const savedAlgorithmOrder = localStorage.getItem('interface.algorithmOrder')
      if (savedAlgorithmOrder) {
        this.algorithmOrder = JSON.parse(savedAlgorithmOrder)
      } else {
        // 默认按照可用算法的顺序
        this.algorithmOrder = this.availableAlgorithms.map(alg => alg.value)
      }
      
      const savedPrediction = localStorage.getItem('interface.prediction')
      if (savedPrediction) {
        this.predictionSettings = JSON.parse(savedPrediction)
      }
    },
    
    // 保存算法设置
    saveAlgorithmSettings() {
      localStorage.setItem('interface.algorithms', JSON.stringify(this.selectedAlgorithms))
      localStorage.setItem('interface.algorithmOrder', JSON.stringify(this.algorithmOrder))
      this.$message.success('平滑算法设置已保存')
    },
    
    // 保存预测模型设置
    savePredictionSettings() {
      localStorage.setItem('interface.prediction', JSON.stringify(this.predictionSettings))
      this.$message.success('预测模型设置已保存')
    },
    
    // 上移算法
    moveUp(row) {
      const index = this.algorithmOrder.indexOf(row.value)
      if (index > 0) {
        // 交换位置
        [this.algorithmOrder[index], this.algorithmOrder[index - 1]] = [this.algorithmOrder[index - 1], this.algorithmOrder[index]]
        this.saveAlgorithmSettings()
      }
    },
    
    // 下移算法
    moveDown(row) {
      const index = this.algorithmOrder.indexOf(row.value)
      if (index < this.algorithmOrder.length - 1) {
        // 交换位置
        [this.algorithmOrder[index], this.algorithmOrder[index + 1]] = [this.algorithmOrder[index + 1], this.algorithmOrder[index]]
        this.saveAlgorithmSettings()
      }
    },
    
    // 处理表格选择
    handleSelectionChange(val) {
      this.selectedAlgorithms = val.map(item => item.value)
      this.saveAlgorithmSettings()
    }
  }
}
</script>

<style scoped>
.interface-settings {
  padding: 20px;
}

.setting-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-desc {
  font-size: 12px;
  color: #909399;
}

.algorithm-settings {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  padding: 10px 0;
}

.algorithm-settings .el-checkbox {
  margin-right: 20px;
  margin-bottom: 10px;
}

.prediction-settings {
  padding: 10px 0;
}

.prediction-settings .el-form-item {
  margin-bottom: 20px;
}
</style>