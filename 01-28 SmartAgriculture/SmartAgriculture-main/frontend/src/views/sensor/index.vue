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
            <el-form-item label="按位置筛选：">
              <el-select placeholder="请选择">
                <el-option key="位置1" label="位置1" value="位置1"></el-option>
                <el-option key="位置2" label="位置2" value="位置2"></el-option>
                <el-option key="位置3" label="位置3" value="位置3"></el-option>
                <el-option key="位置4" label="位置4" value="位置4"></el-option>
              </el-select>
            </el-form-item>

            <el-form-item style="margin-left:0px;">
            <el-button
              style="float:right"
              type="primary"
              @click="handleSearchList()"
              size="small"
              >查询搜索</el-button
            >
            <el-button
              style="float:right;margin-right: 15px"
              @click="handleResetSearch()"
              size="small"
              >重置</el-button
            >
            </el-form-item>
          </el-form>
        </div>
      </el-card>
    </div>
    <el-card class="operate-container" shadow="never">
      <i class="el-icon-tickets"></i>
      <span>数据列表</span>
      <el-button v-if="permission_level === 2" type="primary" class="btn-add" size="mini" @click="handleAdd">新增传感器</el-button>
    </el-card>
    <div class="table-container">
      <el-table
        ref="orderTable"
        :data="list"
        style="width: 100%;"
        @selection-change="handleSelectionChange"
        v-loading="listLoading"
        border
      >
        <el-table-column label="传感器编号" width="400" align="left">
          <template slot-scope="scope">{{ scope.row.id }}</template>
        </el-table-column>
        <el-table-column label="传感器名称" align="left">
          <template slot-scope="scope">{{ scope.row.name }}</template>
        </el-table-column>
        <el-table-column label="传感器位置" align="left">
          <template slot-scope="scope">{{ scope.row.position }}</template>
        </el-table-column>
        <el-table-column label="传感器类型" align="left">
          <template slot-scope="scope">{{ scope.row.sensor_type }}</template>
        </el-table-column>
        <el-table-column label="所在种植区" align="left">
          <template slot-scope="scope">{{ scope.row.greenhouse_name }}</template>
        </el-table-column>

        <el-table-column label="操作" width="240" align="center">
          <template slot-scope="scope">
            <el-button v-if="permission_level === 2" type="primary" size="mini" @click="handleEdit(scope.row)">编辑</el-button>
            <el-button v-if="permission_level === 2" type="danger" size="mini" @click="handleDelete(scope.row.id)">删除</el-button>
            <el-button v-if="permission_level === 2" :type="scope.row.status === 1 ? 'warning' : 'success'" size="mini" @click="handleToggleStatus(scope.row)">{{ scope.row.status === 1 ? '停用' : '启用' }}</el-button>
            <span v-else>无权限操作</span>
          </template>
        </el-table-column>
      </el-table>
    </div>


  <el-dialog
    title="新增传感器"
    :visible.sync="dialogAddVisible"
    width="500px">
    
    <el-form
      label-width="100px"
      size="small"
      :model="ruleForm"
      ref="ruleForm"
    >
      <el-form-item label="传感器名称：" prop="title">
        <el-input v-model="ruleForm.name"></el-input>
      </el-form-item>
      <el-form-item label="传感器类型：" prop="title">
        <el-select v-model="ruleForm.sensor_type" placeholder="请选择">
          <el-option 
            v-for="item in types"
            :key="item"
            :label="item"
            :value="item"
          ></el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="传感器位置：" prop="title">
        <el-input v-model="ruleForm.position"></el-input>
      </el-form-item>
      <el-form-item label="所属大棚：" prop="title">
        <el-select placeholder="请选择" v-model="ruleForm.greenhouse_id">
          <el-option 
            v-for="item in greenhouses"
            :key="item.id"
            :label="item.name"
            :value="item.id"
          ></el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="报警阈值：" prop="title">
        <el-input v-model="ruleForm.alert_threshold"></el-input>
      </el-form-item>

      <el-form-item class="el-btn">
        <el-button @click="dialogAddVisible = false">取 消</el-button>
        <el-button type="primary" @click="submit">确 定</el-button>
      </el-form-item>

    </el-form>
  </el-dialog>

  </div>
</template>
<script>
import { fetchSensorList, createSensor, deleteSensor, updateSensor, fetchTypeList, toggleSensorStatus} from "@/api/sensor";
import { fetchGreenhouseList } from "@/api/greenhouse";
import { mapState } from "vuex";

const defaultListQuery = {
  keyword: ''
};
export default {
  name: "orderList",
  computed: {
    ...mapState({
      permission_level: state => state.user.permission_level
    })
  },
  data() {
    return {
      listQuery: Object.assign({}, defaultListQuery),
      listLoading: false,
      list: [],
      greenhouses: [],
      types: [],
      total: null,
      dialogAddVisible: false,
      ruleForm: {
        id: null,
        title: "",
        content: ""
      }
    };
  },
  created() {
    this.getList();
    fetchGreenhouseList().then(res => {
      this.greenhouses = res.data;
    })
    fetchTypeList().then(res => {
      this.types = res.data;
    })
  },
  methods: {
    handleAdd() {
      if (this.permission_level !== 2) {
        this.$message.error('用户权限不足，请联系管理员');
        return;
      }
      this.ruleForm = {}
      this.dialogAddVisible = true;
    },
    handleDelete(id) {
      if (this.permission_level !== 2) {
        this.$message.error('用户权限不足，请联系管理员');
        return;
      }
      this.$confirm(
        "确定删除吗？",
        "提示",
        {
          confirmButtonText: "确定",
          cancelButtonText: "取消",
          type: "warning"
        }
      ).then(() => {
        
        deleteSensor({id: id}).then(res => {
          this.getList();
        })
      });
    },  
    handleEdit(row) {
      if (this.permission_level !== 2) {
        this.$message.error('用户权限不足，请联系管理员');
        return;
      }
      this.ruleForm = {...row}
      this.dialogAddVisible = true
    },
    handleResetSearch() {
      this.listQuery = Object.assign({}, defaultListQuery);
    },
    handleSearchList() {
      this.getList();
    },
    handleSelectionChange(val) {
      this.multipleSelection = val;
    },
    getList() {
      this.listLoading = true;
      fetchSensorList(this.listQuery).then(response => {
        this.listLoading = false;
        this.list = response.data;
      });
    },
    submit() {
      if (this.ruleForm.id) {
        updateSensor(this.ruleForm).then(res => {
          this.dialogAddVisible = false
          this.getList();
        })
      } else {
        createSensor(this.ruleForm).then(res => {
          this.dialogAddVisible = false
          this.getList();
        })
      }
    },
    handleToggleStatus(row) {
      if (this.permission_level !== 2) {
        this.$message.error('用户权限不足，请联系管理员');
        return;
      }
      this.$confirm(
        `确定${row.status === 1 ? '停用' : '启用'}该传感器吗？`,
        "提示",
        {
          confirmButtonText: "确定",
          cancelButtonText: "取消",
          type: row.status === 1 ? "warning" : "success"
        }
      ).then(() => {
        toggleSensorStatus({id: row.id}).then(res => {
          this.getList();
          this.$message.success(`传感器${row.status === 1 ? '停用' : '启用'}成功`);
        }).catch(err => {
          this.$message.error(`操作失败: ${err.message}`);
        });
      });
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
</style>
