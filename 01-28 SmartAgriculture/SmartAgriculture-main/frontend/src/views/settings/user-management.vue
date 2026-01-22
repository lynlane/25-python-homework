<template>
  <div class="user-management-container">
    <h2 class="settings-title">用户管理</h2>
    
    <!-- 用户列表 -->
    <el-card class="user-list-card">
      <el-table :data="users" style="width: 100%">
        <el-table-column prop="id" label="ID" width="80"></el-table-column>
        <el-table-column prop="username" label="用户名"></el-table-column>
        <el-table-column prop="permission_level" label="权限级别">
          <template slot-scope="scope">
            <el-select v-model="scope.row.permission_level" placeholder="请选择权限" @change="handlePermissionChange(scope.row)">
              <el-option label="普通用户" :value="1"></el-option>
              <el-option label="管理员" :value="2"></el-option>
            </el-select>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template slot-scope="scope">
            <span v-if="scope.row.status === 1">
              <el-tag type="success">已通过</el-tag>
            </span>
            <span v-else-if="scope.row.status === 0">
              <el-tag type="warning">待审核</el-tag>
              <el-button 
                type="primary" 
                size="mini" 
                style="margin-left: 10px;"
                @click="handleApprove(scope.row.id)"
              >
                确认注册
              </el-button>
            </span>
            <span v-else>
              <el-tag type="danger">已拒绝</el-tag>
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template slot-scope="scope">
            <el-button 
              type="danger" 
              size="mini" 
              @click="handleDelete(scope.row.id)"
              :disabled="scope.row.permission_level === 2 && scope.row.username === 'admin'"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { getUsers, updatePermission, deleteUser, approveUser } from '@/api/user' // 假设这些API已存在

export default {
  name: 'UserManagement',
  data() {
    return {
      users: []
    }
  },
  created() {
    this.getUserList()
  },
  methods: {
    getUserList() {
      // 调用获取用户列表的API
      getUsers().then(res => {
        this.users = res.data.records
      }).catch(err => {
        this.$message.error('获取用户列表失败')
        console.error(err)
      })
    },
    handlePermissionChange(row) {
      // 调用修改权限的API
      updatePermission({
        id: row.id,
        permission_level: row.permission_level
      }).then(res => {
        this.$message.success('权限修改成功')
      }).catch(err => {
        this.$message.error('权限修改失败')
        console.error(err)
        // 恢复之前的权限
        this.getUserList()
      })
    },
    handleDelete(id) {
      this.$confirm('确定要删除该用户吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        // 调用删除用户的API
        deleteUser(id).then(res => {
          this.$message.success('用户删除成功')
          this.getUserList()
        }).catch(err => {
          this.$message.error('用户删除失败')
          console.error(err)
        })
      }).catch(() => {
        this.$message.info('已取消删除')
      })
    },
    handleApprove(id) {
      // 调用批准用户注册的API
      approveUser(id).then(res => {
        this.$message.success('用户注册已确认')
        this.getUserList()
      }).catch(err => {
        this.$message.error('用户注册确认失败')
        console.error(err)
      })
    }
  }
}
</script>

<style scoped>
.user-management-container {
  padding: 20px;
}

.settings-title {
  font-size: 20px;
  margin-bottom: 20px;
  color: #333;
}

.user-list-card {
  margin-bottom: 20px;
}
</style>