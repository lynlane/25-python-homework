import Vue from "vue";
import Router from "vue-router";

Vue.use(Router);

/* Layout */
import Layout from "../views/layout/Layout";

// 添加调试信息
console.log('正在加载路由配置')

// 导入未登录提示页面
const Unauthorized = () => import('@/views/unauthorized/index')

// 添加调试信息
console.log('路由配置中添加未登录提示页面')

/**
 * hidden: true                   if `hidden:true` will not show in the sidebar(default is false)
 * alwaysShow: true               if set true, will always show the root menu, whatever its child routes length
 *                                if not set alwaysShow, only more than one route under the children
 *                                it will becomes nested mode, otherwise not show the root menu
 * redirect: noredirect           if `redirect:noredirect` will no redirct in the breadcrumb
 * name:'router-name'             the name is used by <keep-alive> (must set!!!)
 * meta : {
    title: 'title'               the name show in submenu and breadcrumb (recommend set)
    icon: 'svg-name'             the icon show in the sidebar,
  }
 **/
export const constantRouterMap = [{
    path: "/login",
    component: () => import("@/views/login/index"),
    hidden: true
  },
  {
    path: "/register",
    component: () => import("@/views/login/register"),
    hidden: true
  },
  {
    path: "/404",
    component: () => import("@/views/404"),
    hidden: true
  },
  {
    path: '/unauthorized',
    component: Unauthorized,
    hidden: true
  },
  {
    path: "",
    redirect: "/index",
    hidden: true
  },
  {
    path: "/index",
    component: Layout,
    name: "member",
    meta: {
      title: "首页大屏",
      icon: "product-cate"
    },
    children: [
      {
        path: "",
        name: "member",
        component: () => import("@/views/charts/index"),
        meta: {
          title: "首页大屏",
          icon: "product-cate"
        }
      }
    ]
  },
  {
    path: "/sensor",
    component: Layout,
    name: "sensor",
    meta: {
      title: "传感器管理",
      icon: "tree"
    },
    children: [{
        path: "",
        name: "sensor-index",
        component: () => import("@/views/sensor/index"),
        meta: {
          title: "传感器管理",
          icon: "tree"
        }
      }
    ]
  },

  {
    path: "/scan",
    component: Layout,
    name: "scan",
    meta: {
      title: "病虫害识别",
      icon: "eye"
    },
    hidden: true,
    children: [{
        path: "",
        name: "scan-index",
        component: () => import("@/views/scan/index"),
        meta: {
          title: "病虫害识别",
          icon: "yuanqu"
        }
      }
    ]
  },
  {
    path: "/greenhouse",
    component: Layout,
    name: "greenhouse",
    meta: {
      title: "种植区管理",
      icon: "Shezhi-Neirongfenlei"
    },
    children: [{
        path: "",
        name: "greenhouse-index",
        component: () => import("@/views/greenhouse/index"),
        meta: {
          title: "种植区管理",
          icon: "Shezhi-Neirongfenlei"
        }
      }
    ]
  },
  {
    path: "/plant",
    component: Layout,
    name: "plant",
    meta: {
      title: "树种信息",
      icon: "product"
    },
    children: [{
        path: "",
        name: "plant-index",
        component: () => import("@/views/plant/index"),
        meta: {
          title: "树种管理",
          icon: "product"
        }
      },
      {
        path: "productionCycle",
        name: "productionCycle-index",
        component: () => import("@/views/productionCycle/index"),
        meta: {
          title: "生产周期管理",
          icon: "product"
        },
        hidden: true
      }
    ]
  },

  {
    path: "/settings",
    component: Layout,
    name: "settings",
    meta: {
      title: "设置",
      icon: "Shezhi"
    },
    children: [
      {
        path: "",
        redirect: "/settings/security",
        hidden: true
      },
      {
        path: "security",
        name: "security-settings",
        component: () => import("@/views/settings/security"),
        meta: {
          title: "安全设置"
        }
      },
      {
        path: "user-management",
        name: "user-management",
        component: () => import("@/views/settings/user-management"),
        meta: {
          title: "用户管理",
          requireAdmin: true
        }
      },
      {
        path: "data-management",
        name: "data-management",
        component: () => import("@/views/settings/data-management"),
        meta: {
          title: "数据管理",
          requireAdmin: true
        }
      },
      {
        path: "interface",
        name: "interface-management",
        component: () => import("@/views/settings/interface"),
        meta: {
          title: "界面管理"
        }
      }
    ]
  },
  { path: "*", redirect: "/404", hidden: true }
];

export default new Router({
  // mode: 'history', //后端支持可开
  scrollBehavior: () => ({ y: 0 }),
  routes: constantRouterMap
});