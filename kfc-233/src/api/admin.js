import request from '@/utils/reques'

// 获取所有非管理员用户列表
export const getUserList = () => {
  return request({
    url: '/admin/users',
    method: 'GET'
  })
}

// 封号操作
export const banUser = (userId) => {
  return request({
    url: '/admin/ban-user',
    method: 'POST',
    data: {
      user_id: userId,
      action: 'ban'
    }
  })
}

// 解封操作
export const unbanUser = (userId) => {
  return request({
    url: '/admin/ban-user',
    method: 'POST',
    data: {
      user_id: userId,
      action: 'unban'
    }
  })
}

// 搜索用户
export const searchUsers = (keyword) => {
  return request({
    url: '/admin/search-users',
    method: 'GET',
    params: { keyword }
  })
}

// 获取统计数据（可选）
export const getStatistics = () => {
  return request({
    url: '/admin/statistics',
    method: 'GET'
  })
}

// 批量操作（可选）
export const batchBanUsers = (userIds) => {
  return request({
    url: '/admin/batch-ban',
    method: 'POST',
    data: {
      user_ids: userIds,
      action: 'ban'
    }
  })
}

// 批量解封（可选）
export const batchUnbanUsers = (userIds) => {
  return request({
    url: '/admin/batch-ban',
    method: 'POST',
    data: {
      user_ids: userIds,
      action: 'unban'
    }
  })
}

// 注册管理员账号
export const registerAdmin = (username, password) => {
  return request({
    url: '/admin/register',
    method: 'POST',
    data: {
      username: username,
      password: password
    }
  })
}