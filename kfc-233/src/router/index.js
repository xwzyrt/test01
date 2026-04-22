import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
    path: '/',
    redirect: '/login'  // 重定向到实际页面
  },
     {path: '/login',component: () => import("@/views/Longin/LoginPage.vue")},//登录页
     
     //主页
     {
      path: '/zhuye', component: () => import("@/views/kuang/KuangJia.vue"),

      //子路由
      /*children:[
        {path:'home', component: () => import("@/views/kuang/users/HomeJia.vue") },
      ]*/
     },

     //个人空间
     {
      path:'/user', component: () => import("@/views/kuang/users/UserHome.vue"),
      children:[
        {path:'', 
        component: () => import("@/views/kuang/vip/AvatarU.vue")},
        {path:'name',
          component: ()=> import("@/views/kuang/vip/NameU.vue"),
          meta: { title: '修改用户名' }
        },
        {
          path:'password',
          component: () => import("@/views/kuang/vip/PasswordU.vue"),
          meta: { title: '修改密码' }
        },
        {
          path:'avatar',
          component: () => import("@/views/kuang/vip/AvatarU.vue"),
          meta: { title: '修改头像' }
        },
        
        {
          path:'products',
          component: () => import('@/views/kuang/goods/GoodsProducts.vue'),
          meta:{ title: '我的商品'}
        },

        {
          path:'shoppingcar',
          component: () => import('@/views/kuang/goods/ShoppingCar.vue'),
          meta:{ title: '我的购物车'}
        },

        {
          path:'address',
          component: () => import('@/views/kuang/users/AddressContent.vue'),
          meta: {title:'收货地址'}
        },

        {
          path:'orders',
          component: () => import('@/views/kuang/goods/GoodsState.vue'),
          meta: {title:'我的订单'}
        },

         {
          path:'state',
          component: () => import('@/views/kuang/users/OrdersYue.vue'),
          meta: {title:'待发的商品'}
        },
      ]
     },

     //上架商品页
     {
      path:'/goods',
      component: () => import('@/views/kuang/goods/GoodsMee.vue'),
     },
     
     {
      path:'/goodsxingxi',
      component: () => import('@/views/kuang/goods/GoodsXingxi.vue')
     },
     //管理员页
     {
      path:'/admin',
      component: () => import('@/views/kuang/users/AdminiStrators.vue')
     },
  ],
})

export default router
