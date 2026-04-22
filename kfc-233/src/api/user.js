import request from '@/utils/reques' 

//注册接口
export const userRegisterService = (registerData) => {
      // 使用 URLSearchParams 发送表单数据
  const params = new URLSearchParams()
  params.append('username', registerData.username)
  params.append('password', registerData.password)
  return request.post('/login/add', params.toString(), {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded'
    }
  })
}

//登录接口
export const userLoginService = (loginData) => {
  const params = new URLSearchParams()
  params.append('username', loginData.username)
  params.append('password', loginData.password)
  params.append('role', loginData.role)  // 添加角色参数

  return request.post('/login/deng', params.toString(), {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded'
    }
  })
}

// 改名接口
export const userUpdateNameService = (data) => {
  return request.post('/login/updateName', data, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded'
    }
  })
}

//改密码接口
export const userUpdatePasswordService = (data) => {
  return request({
    url: '/login/updatePassword',
    method: 'post',
    data,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 获取用户商品列表
export const getUserGoodsService = (userId) => {
  return request({
    url: `/goods/user/${userId}`,
    method: 'get'
  })
}

// 删除商品
export const deleteGoodsService = (goodsId) => {
  return request({
    url: `/goods/delete/${goodsId}`,
    method: 'delete'
  })
}