<template>
  <div class="app-container">
    <div class="search">
      <el-card class="filter-container" shadow="never">
        <div style="margin-top: 15px">
          <el-form
            :inline="true"
            :model="listQuery"
            size="small"
            label-width="140px"
          >
            <el-form-item label="种植区编号：">
              <el-select placeholder="请选择" v-model="listQuery.greenhouse_id">
                <el-option 
                  v-for="item in greenhouses"
                  :key="item.id"
                  :label="item.name"
                  :value="item.id"
                ></el-option>
              </el-select>
            </el-form-item>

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
              v-model="listQuery.searchDate"
              size="small">
            </el-date-picker>

            <el-form-item v-if="canShowPredictSwitch" label="显示预测：">
              <el-switch v-model="showPredict" size="small"></el-switch>
            </el-form-item>

            <el-form-item label="平滑算法：">
              <el-select placeholder="请选择" v-model="smoothMethod" size="small">
                <el-option 
                  v-for="item in smoothMethods"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                ></el-option>
              </el-select>
            </el-form-item>
            
            <!-- 平滑算法参数配置 -->
            <el-form-item label="算法参数：">
              <div class="algorithm-params">
                <!-- 算法信息提示 -->
                <div class="algorithm-info">
                  <el-popover
                    placement="right"
                    :title="algorithmInfo.title"
                    width="400"
                    trigger="hover"
                    :content="algorithmInfo.content"
                  >
                    <i class="info-icon"></i>
                  </el-popover>
                </div>
                
                <!-- 中位滤波、移动平均、高斯滤波、双边滤波共有的window_size参数 -->
                <template v-if="['median', 'moving_average', 'gaussian', 'bilateral'].includes(smoothMethod)">
                  <div class="param-item">
                    <span class="param-label">window_size</span>
                    <el-input-number 
                      v-model="smoothParams.window_size" 
                      :min="1" 
                      size="small"
                      placeholder="窗口大小">
                    </el-input-number>
                  </div>
                </template>
                
                <!-- 指数平滑的alpha参数 -->
                <template v-if="smoothMethod === 'exponential'">
                  <div class="param-item">
                    <span class="param-label">α</span>
                    <el-input-number 
                      v-model="smoothParams.alpha" 
                      :min="0.01" 
                      :max="0.99" 
                      :step="0.01" 
                      size="small"
                      placeholder="平滑系数">
                    </el-input-number>
                  </div>
                </template>
                
                <!-- 低通滤波的cutoff参数 -->
                <template v-if="smoothMethod === 'low_pass'">
                  <div class="param-item">
                    <span class="param-label">cutoff</span>
                    <el-input-number 
                      v-model="smoothParams.cutoff" 
                      :min="0.01" 
                      :max="0.99" 
                      :step="0.01" 
                      size="small"
                      placeholder="截止频率">
                    </el-input-number>
                  </div>
                </template>
                
                <!-- 卡尔曼滤波的q和r参数 -->
                <template v-if="smoothMethod === 'kalman'">
                  <div class="param-item">
                    <span class="param-label">Q</span>
                    <el-input-number 
                      v-model="smoothParams.q" 
                      :min="0.01" 
                      :step="0.01" 
                      size="small"
                      placeholder="过程噪声">
                    </el-input-number>
                  </div>
                  <div class="param-item">
                    <span class="param-label">R</span>
                    <el-input-number 
                      v-model="smoothParams.r" 
                      :min="0.01" 
                      :step="0.01" 
                      size="small"
                      placeholder="测量噪声">
                    </el-input-number>
                  </div>
                </template>
                
                <!-- 高斯滤波的sigma参数 -->
                <template v-if="smoothMethod === 'gaussian'">
                  <div class="param-item">
                    <span class="param-label">σ</span>
                    <el-input-number 
                      v-model="smoothParams.sigma" 
                      :min="0.1" 
                      :step="0.1" 
                      size="small"
                      placeholder="高斯标准差">
                    </el-input-number>
                  </div>
                </template>
                
                <!-- 双边滤波的sigma_d和sigma_r参数 -->
                <template v-if="smoothMethod === 'bilateral'">
                  <div class="param-item">
                    <span class="param-label">σ_d</span>
                    <el-input-number 
                      v-model="smoothParams.sigma_d" 
                      :min="0.1" 
                      :step="0.1" 
                      size="small"
                      placeholder="空间标准差">
                    </el-input-number>
                  </div>
                  <div class="param-item">
                    <span class="param-label">σ_r</span>
                    <el-input-number 
                      v-model="smoothParams.sigma_r" 
                      :min="0.1" 
                      :step="0.1" 
                      size="small"
                      placeholder="值域标准差">
                    </el-input-number>
                  </div>
                </template>
                
                <!-- 小波去噪的wavelet和level参数 -->
                <template v-if="smoothMethod === 'wavelet'">
                  <div class="param-item">
                    <span class="param-label">wavelet</span>
                    <el-select 
                      v-model="smoothParams.wavelet" 
                      placeholder="小波基" 
                      size="small">
                      <el-option label="db4" value="db4"></el-option>
                      <el-option label="db6" value="db6"></el-option>
                      <el-option label="sym4" value="sym4"></el-option>
                      <el-option label="sym6" value="sym6"></el-option>
                    </el-select>
                  </div>
                  <div class="param-item">
                    <span class="param-label">level</span>
                    <el-input-number 
                      v-model="smoothParams.level" 
                      :min="1" 
                      :step="1" 
                      size="small"
                      placeholder="分解层数">
                    </el-input-number>
                  </div>
                </template>
                

                
                <!-- 移动加权平均滤波的参数 -->
                <template v-if="smoothMethod === 'weighted_moving_average'">
                  <div class="param-item">
                    <span class="param-label">window_size</span>
                    <el-input-number 
                      v-model="smoothParams.window_size" 
                      :min="1" 
                      size="small"
                      placeholder="窗口大小">
                    </el-input-number>
                  </div>
                </template>
                

              </div>
            </el-form-item>

            <el-form-item style="margin-left:0px;">
            <el-button
              style="float:right;margin-right: 15px"
              @click="handleSearchList()"
              :loading="refreshLoading"
              :disabled="refreshLoading"
              size="small"
              >
              <template v-if="refreshLoading">刷新中...</template>
              <template v-else>刷新</template>
            </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-card>
    </div>
    
    <div style="display: flex;">

      <el-card class="box-card" style="margin-top: 30px; flex: 1;">
        <div slot="header" class="clearfix">
          <span>空气温度</span>
        </div>
        <div>
          <ve-line 
          :data="datas.chat1"
          height="300px"
          :settings="{
            xAxis: {
              type: 'time',
              axisLabel: {
                formatter: '{yyyy}-{MM}-{dd} {HH}:{mm}'
              }
            },
            xField: '日期',
            yField: ['空气温度', '平滑温度'],
            seriesStyle: {
              '平滑温度': {
                lineStyle: {
                  width: 1,
                  color: '#ff0000'
                }
              }
            },
            markLine: {
              data: currentTime ? [{ xAxis: currentTime }] : [],
              lineStyle: {
                type: 'dashed',
                color: '#999'
              },
              symbol: ['none', 'none']
            }
          }"
          ></ve-line>
        </div>
      </el-card>
      
      <el-card class="box-card" style="margin-top: 30px; flex: 1; margin-left: 20px;">
        <div slot="header" class="clearfix">
          <span>空气湿度</span>
        </div>
        <div>
          <ve-line 
          :data="datas.chat2"
          height="300px"
          :settings="{
            xAxis: {
              type: 'time',
              axisLabel: {
                formatter: '{yyyy}-{MM}-{dd} {HH}:{mm}'
              }
            },
            xField: '日期',
            yField: ['空气湿度', '平滑湿度'],
            seriesStyle: {
              '平滑湿度': {
                lineStyle: {
                  width: 1,
                  color: '#ff0000'
                }
              }
            },
            markLine: {
              data: currentTime ? [{ xAxis: currentTime }] : [],
              lineStyle: {
                type: 'dashed',
                color: '#999'
              },
              symbol: ['none', 'none']
            }
          }"
          ></ve-line>
        </div>
      </el-card>

      <el-card class="box-card" style="margin-top: 30px; flex: 1; margin-left: 20px;">
        <div slot="header" class="clearfix">
          <span>二氧化碳浓度</span>
        </div>
        <div>
          <ve-line 
          :data="datas.chat3"
          height="300px"
          :settings="{
            xAxis: {
              type: 'time',
              axisLabel: {
                formatter: '{yyyy}-{MM}-{dd} {HH}:{mm}'
              }
            },
            xField: '日期',
            yField: ['二氧化碳浓度', '平滑二氧化碳'],
            seriesStyle: {
              '平滑二氧化碳': {
                lineStyle: {
                  width: 1,
                  color: '#ff0000'
                }
              }
            },
            markLine: {
              data: currentTime ? [{ xAxis: currentTime }] : [],
              lineStyle: {
                type: 'dashed',
                color: '#999'
              },
              symbol: ['none', 'none']
            }
          }"
          ></ve-line>
        </div>
      </el-card>

    </div>

    
    <div style="display: flex;">

      <el-card class="box-card" style="margin-top: 30px; flex: 1;">
        <div slot="header" class="clearfix">
          <span>光照度</span>
        </div>
        <div>
          <ve-line 
          :data="datas.chat4"
          height="300px"
          :settings="{
            xAxis: {
              type: 'time',
              axisLabel: {
                formatter: '{yyyy}-{MM}-{dd} {HH}:{mm}'
              }
            },
            xField: '日期',
            yField: ['光照度', '平滑光照度'],
            seriesStyle: {
              '平滑光照度': {
                lineStyle: {
                  width: 1,
                  color: '#ff0000'
                }
              }
            },
            markLine: {
              data: currentTime ? [{ xAxis: currentTime }] : [],
              lineStyle: {
                type: 'dashed',
                color: '#999'
              },
              symbol: ['none', 'none']
            }
          }"
          ></ve-line>
        </div>
      </el-card>

      <el-card class="box-card" style="margin-top: 30px; flex: 1; margin-left: 20px;">
        <div slot="header" class="clearfix">
          <span>土壤温度</span>
        </div>
        <div>
          <ve-line 
          :data="datas.chat5"
          height="300px"
          :settings="{
            xAxis: {
              type: 'time',
              axisLabel: {
                formatter: '{yyyy}-{MM}-{dd} {HH}:{mm}'
              }
            },
            xField: '日期',
            yField: ['土壤温度', '平滑土壤温度'],
            seriesStyle: {
              '平滑土壤温度': {
                lineStyle: {
                  width: 1,
                  color: '#ff0000'
                }
              }
            },
            markLine: {
              data: currentTime ? [{ xAxis: currentTime }] : [],
              lineStyle: {
                type: 'dashed',
                color: '#999'
              },
              symbol: ['none', 'none']
            }
          }"
          ></ve-line>
        </div>
      </el-card>

      <el-card class="box-card" style="margin-top: 30px; flex: 1; margin-left: 20px;">
        <div slot="header" class="clearfix">
          <span>土壤湿度</span>
        </div>
        <div>
          <ve-line 
          :data="datas.chat6"
          height="300px"
          :settings="{
            xAxis: {
              type: 'time',
              axisLabel: {
                formatter: '{yyyy}-{MM}-{dd} {HH}:{mm}'
              }
            },
            xField: '日期',
            yField: ['土壤湿度', '平滑土壤湿度'],
            seriesStyle: {
              '平滑土壤湿度': {
                lineStyle: {
                  width: 1,
                  color: '#ff0000'
                }
              }
            },
            markLine: {
              data: currentTime ? [{ xAxis: currentTime }] : [],
              lineStyle: {
                type: 'dashed',
                color: '#999'
              },
              symbol: ['none', 'none']
            }
          }"
          ></ve-line>
        </div>
      </el-card>

    </div>


  </div>
</template>
<script>
import { getChartList, getChartListRealtime, stopChartListRealtime } from "@/api/chart";
import { fetchGreenhouseList } from "@/api/greenhouse";

const defaultListQuery = {
  greenhouse_id: 0,
  start_date: null,
  end_date: null,
  searchDate: null
};

export default {
  name: "orderList",
  data() {
    return {
      listQuery: Object.assign({}, defaultListQuery),
      listLoading: false,
      refreshLoading: false, // 刷新按钮加载状态
      greenhouses: [],
      showPredict: true, // 显示/隐藏预测的开关
      currentTime: null, // 当前时间，用于图表中的垂直虚线
      datas: {
        chat1: { columns: ['日期', '空气温度', '平滑温度'], rows: [] },
        chat2: { columns: ['日期', '空气湿度', '平滑湿度'], rows: [] },
        chat3: { columns: ['日期', '二氧化碳浓度', '平滑二氧化碳'], rows: [] },
        chat4: { columns: ['日期', '光照度', '平滑光照度'], rows: [] },
        chat5: { columns: ['日期', '土壤温度', '平滑土壤温度'], rows: [] },
        chat6: { columns: ['日期', '土壤湿度', '平滑土壤湿度'], rows: [] }
      },
      // 平滑算法选择
      smoothMethod: 'bilateral', // 默认使用双边滤波
      // 平滑算法选项
      allSmoothMethods: [
        { value: 'median', label: '中位滤波' },
        { value: 'moving_average', label: '移动平均' },
        { value: 'exponential', label: '指数平滑' },
        { value: 'gaussian', label: '高斯滤波' },
        { value: 'low_pass', label: '低通滤波' },
        { value: 'kalman', label: '卡尔曼滤波' },
        { value: 'bilateral', label: '双边滤波' },
        { value: 'wavelet', label: '小波去噪' },
        { value: 'weighted_moving_average', label: '移动加权平均' }
      ],
      // 预测模型设置
      predictionSettings: {
        allowPrediction: true,
        defaultShowPrediction: false
      },
      // 平滑算法参数
      smoothParams: {
        window_size: 10,  // 默认窗口大小
        alpha: 0.3,       // 默认平滑系数
        cutoff: 0.3,      // 默认截止频率
        q: 0.1,           // 默认过程噪声
        r: 0.1,           // 默认测量噪声
        sigma: 1.0,       // 默认高斯标准差
        sigma_d: 50,      // 默认空间标准差
        sigma_r: 50,      // 默认值域标准差
        wavelet: 'db4',    // 默认小波基
        level: 1,          // 默认分解层数
      },
      // 算法信息配置
      algorithmInfos: {
        median: {
          title: '中位滤波',
          content: '公式：y[i] = median(x[i-w/2:i+w/2])\n参数含义：window_size(w)为窗口大小，控制平滑程度\n操作意义：窗口越大，平滑效果越强，但会丢失细节\n功能性质：适合去除孤立的异常值，对脉冲噪声有很好的抑制作用'
        },
        moving_average: {
          title: '移动平均',
          content: '公式：y[i] = (x[i-w/2] + ... + x[i+w/2])/w\n参数含义：window_size(w)为窗口大小，控制平滑程度\n操作意义：窗口越大，平滑效果越强，但会导致信号延迟\n功能性质：适合去除高频噪声，平滑波动较大的数据'
        },
        exponential: {
          title: '指数平滑',
          content: '公式：y[i] = αx[i] + (1-α)y[i-1]\n参数含义：α为平滑系数，控制对新数据的权重\n操作意义：α越大，对新数据反应越敏感，平滑效果越弱\n功能性质：适合处理缓慢变化的数据，计算简单，实时性好'
        },
        gaussian: {
          title: '高斯滤波',
          content: '公式：y[i] = Σ(x[j] * exp(-(i-j)²/(2σ²))) / Σ(exp(-(i-j)²/(2σ²)))\n参数含义：window_size(w)为窗口大小，σ为高斯标准差\n操作意义：w和σ越大，平滑效果越强\n功能性质：适合去除高斯噪声，平滑效果自然，细节保留较好'
        },
        low_pass: {
          title: '低通滤波',
          content: '公式：y[i] = (x[i] + cutoff*y[i-1])/(1+cutoff)\n参数含义：cutoff为截止频率，控制滤波效果\n操作意义：cutoff越大，允许通过的高频成分越多\n功能性质：适合去除高频噪声，保留低频信号\n功能性质：适合去除高频噪声，保留低频信号'
        },
        kalman: {
          title: '卡尔曼滤波',
          content: '公式：\n预测：x̂[k|k-1] = Ax[k-1|k-1] + Bu[k]\n更新：x̂[k|k] = x̂[k|k-1] + K[k](z[k] - Hx̂[k|k-1])\n参数含义：Q为过程噪声协方差，R为测量噪声协方差\n操作意义：Q越大，越信任测量值；R越大，越信任预测值\n功能性质：适合处理具有线性动态系统的信号，能有效融合预测和测量值'
        },
        bilateral: {
          title: '双边滤波',
          content: '公式：y[i] = Σ(x[j] * exp(-(i-j)²/(2σ_d²)) * exp(-(x[i]-x[j])²/(2σ_r²))) / Σ(...)\n参数含义：σ_d为空间标准差，σ_r为值域标准差\n操作意义：σ_d控制空间平滑范围，σ_r控制灰度相似性权重\n功能性质：适合边缘保留平滑，在平滑区域的同时保持边缘清晰'
        },
        wavelet: {
          title: '小波去噪',
          content: '公式：\n1. 小波分解：x = W*c + e\n2. 阈值处理：c = T(c, λ)\n3. 小波重构：y = W*c\n参数含义：wavelet为小波基，level为分解层数\n操作意义：不同小波基适合不同类型信号，分解层数控制细节保留程度\n功能性质：适合处理非平稳信号，能有效去除噪声同时保留信号特征'
        },
        weighted_moving_average: {
          title: '移动加权平均滤波',
          content: '公式：y[i] = Σ(w[j]*x[j]) / Σ(w[j])\n参数含义：window_size为窗口大小，w[j]为权重数组\n操作意义：越靠近当前时刻的权重越高，既平滑噪声，又让曲线贴合真实趋势\n功能性质：适合农业慢变数据，能精准捕捉峰谷值，无明显偏移'
        }
      }
    };
  },
  computed: {
    // 根据当前选择的算法返回相应的算法信息
    algorithmInfo() {
      return this.algorithmInfos[this.smoothMethod] || {
        title: '未知算法',
        content: '暂无算法信息'
      };
    },
    // 根据界面管理设置生成实际显示的平滑算法列表
    smoothMethods() {
      const savedAlgorithms = localStorage.getItem('interface.algorithms');
      const savedAlgorithmOrder = localStorage.getItem('interface.algorithmOrder');
      
      let selectedValues = [];
      if (savedAlgorithms) {
        selectedValues = JSON.parse(savedAlgorithms);
      } else {
        // 默认选择所有算法
        selectedValues = this.allSmoothMethods.map(alg => alg.value);
      }
      
      // 获取可用的算法
      const availableAlgorithms = this.allSmoothMethods.filter(alg => selectedValues.includes(alg.value));
      
      // 根据保存的排序顺序排序
      if (savedAlgorithmOrder) {
        const algorithmOrder = JSON.parse(savedAlgorithmOrder);
        // 按照排序顺序排列可用算法
        return algorithmOrder
          .map(value => availableAlgorithms.find(alg => alg.value === value))
          .filter(Boolean);
      } else {
        // 默认按照原顺序
        return availableAlgorithms;
      }
    },
    // 是否允许显示预测开关
    canShowPredictSwitch() {
      const savedPrediction = localStorage.getItem('interface.prediction');
      if (savedPrediction) {
        const predictionSettings = JSON.parse(savedPrediction);
        return predictionSettings.allowPrediction;
      }
      return true;
    }
  },
  watch: {
    // 监听预测开关变化，重新获取数据
    showPredict(newVal, oldVal) {
      if (newVal !== oldVal) {
        this.handleSearchList();
      }
    },
    // 监听平滑算法变化，重新获取数据
    smoothMethod(newVal, oldVal) {
      if (newVal !== oldVal) {
        this.handleSearchList();
      }
    },
    // 监听平滑算法参数变化，重新获取数据
    smoothParams: {
      handler(newVal, oldVal) {
        this.handleSearchList();
      },
      deep: true
    },
    // 监听大棚编号变化，自动请求数据
    'listQuery.greenhouse_id'(newVal, oldVal) {
      if (newVal !== oldVal) {
        this.handleSearchList();
      }
    },
    // 监听时间范围变化，自动请求数据
    'listQuery.searchDate'(newVal, oldVal) {
      if (newVal && newVal.length === 2) {
        this.handleSearchList();
      }
    }
  },
  created() {
        // 加载界面管理设置
        this.loadInterfaceSettings();
        
        // 设置默认时间范围为当前时间-24h到当前时间+1h，这样会包含未来时间，触发预测
        const now = new Date();
        const startDate = new Date(now.getTime() - 24 * 60 * 60 * 1000); // 过去24小时
        const endDate = new Date(now.getTime() + 60 * 60 * 1000); // 未来1小时
        // 格式化日期为yyyy-MM-dd HH:mm格式
        const formatDate = (date) => {
            const year = date.getFullYear();
            const month = String(date.getMonth() + 1).padStart(2, '0');
            const day = String(date.getDate()).padStart(2, '0');
            const hours = String(date.getHours()).padStart(2, '0');
            const minutes = String(date.getMinutes()).padStart(2, '0');
            return `${year}-${month}-${day} ${hours}:${minutes}`;
        };
        this.listQuery.searchDate = [formatDate(startDate), formatDate(endDate)];
    
    this.initWebSocket();
    fetchGreenhouseList().then(res => {
      this.greenhouses = res.data
      if (this.greenhouses.length > 0) {
        defaultListQuery.greenhouse_id = this.greenhouses[0].id
        this.listQuery = {...defaultListQuery, searchDate: this.listQuery.searchDate}
        this.handleSearchList();
      }
    }).catch(error => {
      console.error('获取种植区列表失败:', error);
      this.$message.error('获取种植区列表失败');
    })
  },
  methods: {
    // 加载界面管理设置
    loadInterfaceSettings() {
      // 加载预测模型设置
      const savedPrediction = localStorage.getItem('interface.prediction');
      if (savedPrediction) {
        const predictionSettings = JSON.parse(savedPrediction);
        this.predictionSettings = predictionSettings;
        // 设置默认显示预测值
        if (predictionSettings.allowPrediction) {
          this.showPredict = predictionSettings.defaultShowPrediction;
        } else {
          this.showPredict = false;
        }
      }
      
      // 加载平滑算法设置
      const savedAlgorithms = localStorage.getItem('interface.algorithms');
      if (savedAlgorithms) {
        const selectedValues = JSON.parse(savedAlgorithms);
        // 确保当前选择的算法在可用列表中
        if (!selectedValues.includes(this.smoothMethod)) {
          // 如果当前算法不在可用列表中，选择第一个可用算法
          if (selectedValues.length > 0) {
            this.smoothMethod = selectedValues[0];
          }
        }
      }
    },
    getListRealtime() {
      console.log('=== 开始获取实时数据 ===');
      this.listLoading = true;
      this.refreshLoading = true; // 设置刷新按钮加载状态
      // 添加预测开关信息到请求参数
      const requestParams = {
        ...this.listQuery,
        show_predict: this.showPredict
      };
      getChartListRealtime(requestParams).then(response => {
        this.listLoading = false;
        this.refreshLoading = false; // 重置刷新按钮加载状态
        console.log('=== 实时数据响应详情 ===');
        console.log('完整响应数据:', response);
        
        // 提取并保存当前时间
        if (response.current_time) {
          this.currentTime = response.current_time;
          console.log('保存当前时间:', this.currentTime);
        }
        
        // 显示每个图表接收到的数据
        if (response.data) {
          for (const chartKey in response.data) {
            const chartData = response.data[chartKey];
            console.log(`\n${chartKey}数据:`);
            console.log(`  列名: ${chartData.columns}`);
            console.log(`  数据行数: ${chartData.rows ? chartData.rows.length : 0}`);
            if (chartData.rows && chartData.rows.length > 0) {
              console.log(`  第一条数据:`, chartData.rows[0]);
              console.log(`  最后一条数据:`, chartData.rows[chartData.rows.length - 1]);
            }
          }
        }
        
        // 处理数据，只显示被预测参数的预测数据
        this.datas = this.processChartData(response.data);
        console.log('=== 更新datas后的数据结构 ===');
        console.log('图表列表:', Object.keys(this.datas));
      }).catch(error => {
        this.listLoading = false;
        this.refreshLoading = false; // 重置刷新按钮加载状态
        console.error('获取实时数据失败:', error);
        this.$message.error('获取实时数据失败');
      });
    },

    // 处理数据，只显示被预测参数的预测数据
    processChartData(data) {
      // 现在后端已经处理好了数据格式，前端只需要直接使用即可
      return data;
    },
    
    handleSearchList() {
      console.log('=== 开始搜索数据 ===');
      console.log('搜索条件:', this.listQuery);
      this.listLoading = true;
      this.refreshLoading = true; // 设置刷新按钮加载状态
      if (this.listQuery.searchDate) {
        console.log("=== 获取历史数据 ===");
        stopChartListRealtime()
        this.listQuery.start_date = this.listQuery.searchDate[0]
        this.listQuery.end_date = this.listQuery.searchDate[1]
        // 添加预测开关和平滑算法信息到请求参数
        const requestParams = {
          ...this.listQuery,
          show_predict: this.showPredict,
          smooth_method: this.smoothMethod,
          smooth_params: this.smoothParams
        };
        getChartList(requestParams).then(res => {
          console.log('=== 历史数据响应详情 ===');
          console.log('请求参数:', requestParams);
          console.log('完整响应数据:', res);
          
          // 提取并保存当前时间
          if (res.current_time) {
            this.currentTime = res.current_time;
            console.log('保存当前时间:', this.currentTime);
          }
          
          // 显示每个图表接收到的数据
          if (res.data) {
            for (const chartKey in res.data) {
              const chartData = res.data[chartKey];
              console.log(`\n${chartKey}数据:`);
              console.log(`  列名: ${chartData.columns}`);
              console.log(`  数据行数: ${chartData.rows ? chartData.rows.length : 0}`);
              if (chartData.rows && chartData.rows.length > 0) {
                console.log(`  第一条数据:`, chartData.rows[0]);
                console.log(`  最后一条数据:`, chartData.rows[chartData.rows.length - 1]);
              }
            }
          }
          
          this.listLoading = false;
          this.refreshLoading = false; // 重置刷新按钮加载状态
          // 处理数据，只显示被预测参数的预测数据
          this.datas = this.processChartData(res.data);
          console.log('=== 更新datas后的数据结构 ===');
          console.log('图表列表:', Object.keys(this.datas));
        }).catch(error => {
          this.listLoading = false;
          this.refreshLoading = false; // 重置刷新按钮加载状态
          console.error('获取历史数据失败:', error);
          this.$message.error('获取历史数据失败');
        })
      } else {
        console.log("=== 获取实时数据 ===");
        this.getListRealtime();
      }
    },

    initWebSocket(){ //初始化weosocket
      const wsuri = "ws://60.204.149.135:8080/ws/socketServer/1/homework"
      console.log('初始化WebSocket，wsuri:', wsuri);
      this.websock = new WebSocket(wsuri);
      this.websock.onmessage = this.websocketonmessage;
      this.websock.onopen = this.websocketonopen;
      this.websock.onerror = this.websocketonerror;
      this.websock.onclose = this.websocketclose;
    },
    websocketonopen(){ //连接建立之后执行send方法发送数据
      console.log('WebSocket连接建立成功');
    },
    websocketonerror(){//连接建立失败重连
      console.error('WebSocket连接建立失败，准备重连');
      this.initWebSocket();
    },
    websocketonmessage(e){ //数据接收
      console.log('=== WebSocket数据接收 ===');
      console.log('原始WebSocket消息:', e.data);
      let msg = JSON.parse(JSON.parse(e.data).message)
      console.log('解析后WebSocket消息:', msg);
      
      if(msg.type == "error") {
        console.log('WebSocket错误消息:', msg.content);
        this.$notify({
          title: '警告',
          message: msg.content,
          type: 'error'
        });
      } else if(msg.type == "warning") {
        console.log('WebSocket警告消息:', msg.content);
        this.$notify({
          title: '警告',
          message: msg.content,
          type: 'warning'
        });
      } else {
        console.log('=== WebSocket图表数据详情 ===');
        console.log('完整图表数据:', msg);
        
        // 提取并保存当前时间
        if (msg.current_time) {
          this.currentTime = msg.current_time;
          console.log('保存当前时间:', this.currentTime);
          // 从msg中移除current_time，避免影响图表数据处理
          const { current_time, ...chartData } = msg;
          msg = chartData;
        }
        
        // 显示每个图表接收到的数据
        if (msg) {
          for (const chartKey in msg) {
            const chartData = msg[chartKey];
            console.log(`\n${chartKey}数据:`);
            console.log(`  列名: ${chartData.columns}`);
            console.log(`  数据行数: ${chartData.rows ? chartData.rows.length : 0}`);
            if (chartData.rows && chartData.rows.length > 0) {
              console.log(`  第一条数据:`, chartData.rows[0]);
              console.log(`  最后一条数据:`, chartData.rows[chartData.rows.length - 1]);
            }
          }
        }
        
        // 处理数据，只显示被预测参数的预测数据
        this.datas = this.processChartData({...msg});
        console.log('=== 更新datas后的数据结构 ===');
        console.log('图表列表:', Object.keys(this.datas));
      }
      
    },
    websocketclose(e){  //关闭
      console.log('WebSocket断开连接', e);
      // this.$message.error("断开连接")
    }

  }
};
</script>
<style scoped>
.input-width {
  width: 203px;
}
.app-container .el-dialog {
  width: 70% !important;
  margin-top: 20px !important;
}
.app-container .el-dialog__body {
  height: 550px;
  width: 100%;
  overflow: auto;
}
.app-container img {
  max-width: 100%;
}

.search .el-card__body {
  padding: 0;
  padding-right: 20px;
}
.export-excel-wrapper {
  float: right;
}
.el-btn {
  margin-top:20px !important;
}
.algorithm-params {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
  align-items: center;
}

/* 算法信息提示图标 */
.algorithm-info {
  margin-right: 10px;
}

.info-icon {
  display: inline-block;
  width: 20px;
  height: 20px;
  border: 1px solid #d9d9d9;
  border-radius: 50%;
  text-align: center;
  line-height: 18px;
  font-style: normal;
  font-size: 12px;
  color: #8c8c8c;
  cursor: pointer;
  background-color: #f5f5f5;
  transition: all 0.3s;
}

.info-icon:hover {
  color: #1890ff;
  border-color: #1890ff;
  background-color: #e6f7ff;
}

/* 参数项布局 */
.param-item {
  display: flex;
  align-items: center;
  gap: 5px;
}

/* 参数标签样式 */
.param-label {
  display: inline-block;
  min-width: 50px;
  font-size: 14px;
  color: #666;
  text-align: right;
  font-weight: 500;
}

/* 参数输入框样式 */
.algorithm-params .el-input-number,
.algorithm-params .el-select {
  width: 120px;
}

/* 弹窗样式 */
.el-popover {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  border-radius: 4px;
}

.el-popover__title {
  font-weight: 600;
  color: #262626;
}

.el-popover__content {
  font-size: 13px;
  line-height: 1.5;
  color: #595959;
  white-space: pre-wrap;
}
</style>
