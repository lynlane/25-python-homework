<template>
  <div class="app-container">
    <el-card class="filter-container" shadow="never">
      <div>
        <i class="el-icon-search"></i>
        <span>筛选搜索</span>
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
      </div>
      <div style="margin-top: 15px">
        <el-form
          :inline="true"
          :model="listQuery"
          size="small"
          label-width="140px"
        >
          <el-form-item label="输入搜索：">
            <el-input
              v-model="listQuery.username"
              class="input-width"
              placeholder="用户名"
            ></el-input>
          </el-form-item>
        </el-form>
      </div>
    </el-card>
    <el-card class="operate-container" shadow="never">
      <i class="el-icon-tickets"></i>
      <span>数据列表</span>
      <el-button size="mini" class="btn-add" @click="handleAdd()">添加</el-button
      >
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
        <el-table-column label="编号" width="80" align="center">
          <template slot-scope="scope">{{ scope.row.id }}</template>
        </el-table-column>
        <el-table-column label="用户名" align="center">
          <template slot-scope="scope">{{ scope.row.username }}</template>
        </el-table-column>
        <el-table-column label="状态" align="center">
          <template slot-scope="scope">
            <el-tag v-if="scope.row.status === 0" type="warning">待审核</el-tag>
            <el-tag v-else-if="scope.row.status === 1" type="success">已通过</el-tag>
            <el-tag v-else type="danger">已拒绝</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="300" align="center">
          <template slot-scope="scope">
            <el-button v-if="scope.row.status === 0" size="mini" type="success" @click="approveUser(scope.row.id)">通过</el-button
            >
            <el-button v-if="scope.row.status === 0" size="mini" type="danger" @click="rejectUser(scope.row.id)">拒绝</el-button
            >
            <el-button size="mini" @click="handleEdit(scope.row.id)">编辑</el-button
            >
            <el-button
              size="mini"
              type="danger"
              @click="deleteAdmin(scope.row.id)"
              >删除</el-button
            >
          </template>
        </el-table-column>
      </el-table>
    </div>

    <div class="pagination-container">
      <el-pagination
        background
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        layout="total, sizes,prev, pager, next,jumper"
        :current-page.sync="listQuery.pageNum"
        :page-size="listQuery.pageSize"
        :page-sizes="[5, 10, 15]"
        :total="total"
      ></el-pagination>
    </div>
  </div>
</template>
<script>
import { fetchList, deleteAdmin, approveUser, rejectUser } from "@/api/admin";
import { formatDate } from "@/utils/date";
import store from "@/store";
const defaultListQuery = {
  pageNum: 1,
  pageSize: 5,
  username: null
};
export default {
  name: "orderList",
  data() {
    return {
      listQuery: Object.assign({}, defaultListQuery),
      listLoading: true,
      list: null,
      total: null
    };
  },
  created() {
    // 添加调试信息
    console.log('管理员用户管理页面已加载')
    this.getList();
  },
  filters: {
    formatCreateTime(time) {
      let date = new Date(time);
      return formatDate(date, "yyyy-MM-dd hh:mm:ss");
    }
  },
  methods: {
    getAuth(index){
      return store.state.user.roles.indexOf(index) != -1;
    },
    handleResetSearch() {
      this.listQuery = Object.assign({}, defaultListQuery);
    },
    handleSearchList() {
      this.listQuery.pageNum = 1;
      this.getList();
    },
    handleSelectionChange(val) {
      this.multipleSelection = val;
    },
    handleAdd() {
      this.$router.push({ path: "/setting/addAdmin" });
    },
    handleEdit(id) {
      this.$router.push({ path: "/setting/editAdmin", query: { id: id } });
    },
    handleSizeChange(val) {
      this.listQuery.pageNum = 1;
      this.listQuery.pageSize = val;
      this.getList();
    },
    handleCurrentChange(val) {
      this.listQuery.pageNum = val;
      this.getList();
    },
    getList() {
      this.listLoading = true;
      // 添加调试信息
      console.log('获取用户列表，参数：', this.listQuery)
      fetchList(this.listQuery).then(response => {
        // 添加调试信息
        console.log('获取用户列表成功，结果：', response.data)
        this.listLoading = false;
        this.list = response.data.records;
        this.total = response.data.total;
      }).catch(err => {
        // 添加调试信息
        console.error('获取用户列表失败：', err)
        this.listLoading = false;
      });
    },
    deleteAdmin(id) {
      this.$confirm("是否要进行该删除操作?", "提示", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning"
      }).then(() => {
        let params = new URLSearchParams();
        params.append("id", id);
        // 添加调试信息
        console.log('删除用户，ID：', id)
        deleteAdmin(params).then(response => {
          // 添加调试信息
          console.log('删除用户成功：', response)
          this.$message({
            message: "删除成功！",
            type: "success",
            duration: 1000
          });
          this.getList();
        }).catch(err => {
          // 添加调试信息
          console.error('删除用户失败：', err)
        });
      });
    },
    // 审核通过用户
    approveUser(id) {
      // 添加调试信息
      console.log('审核通过用户，ID：', id)
      
      this.$confirm("是否通过该用户的注册申请?", "提示", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning"
      }).then(() => {
        approveUser({ id }).then(response => {
          // 添加调试信息
          console.log('审核通过成功：', response)
          
          this.$message({
            message: "审核通过成功！",
            type: "success",
            duration: 1000
          });
          this.getList();
        }).catch(err => {
          // 添加调试信息
          console.error('审核通过失败：', err)
        });
      });
    },
    // 拒绝用户
    rejectUser(id) {
      // 添加调试信息
      console.log('拒绝用户，ID：', id)
      
      this.$confirm("是否拒绝该用户的注册申请?", "提示", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning"
      }).then(() => {
        rejectUser({ id }).then(response => {
          // 添加调试信息
          console.log('拒绝成功：', response)
          
          this.$message({
            message: "拒绝成功！",
            type: "success",
            duration: 1000
          });
          this.getList();
        }).catch(err => {
          // 添加调试信息
          console.error('拒绝失败：', err)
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
</style>
