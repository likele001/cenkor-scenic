import { useState } from "react";
import { Layout, Menu, Button, Avatar, Badge, Tooltip, Drawer } from "antd";
import { Outlet, useNavigate, useLocation } from "react-router-dom";
import {
  DashboardOutlined,
  TeamOutlined,
  SafetyCertificateOutlined,
  EnvironmentOutlined,
  CalendarOutlined,
  ScanOutlined,
  WarningOutlined,
  ToolOutlined,
  CameraOutlined,
  SolutionOutlined,
  ThunderboltOutlined,
  FileTextOutlined,
  TableOutlined,
  BellOutlined,
  AppstoreOutlined,
  CloudDownloadOutlined,
  SettingOutlined,
  LogoutOutlined,
  MenuUnfoldOutlined,
  MenuFoldOutlined,
} from "@ant-design/icons";
import { useAuthStore } from "../stores/auth";

const { Header, Sider, Content } = Layout;

type MenuEntry = { key: string; icon: React.ReactNode; label: string; group: string; sub?: string };

const ENTRIES: MenuEntry[] = [
  { key: "/", icon: <DashboardOutlined />, label: "工作台", group: "总览", sub: "今日巡检与隐患态势" },
  { key: "/users", icon: <TeamOutlined />, label: "用户管理", group: "组织与权限", sub: "账号与所属岗位" },
  { key: "/roles", icon: <SafetyCertificateOutlined />, label: "角色权限", group: "组织与权限", sub: "角色与权限点分配" },
  { key: "/points", icon: <EnvironmentOutlined />, label: "点位管理", group: "巡检业务", sub: "巡检点位与二维码" },
  { key: "/plans", icon: <CalendarOutlined />, label: "巡检计划", group: "巡检业务", sub: "周期计划与完成率" },
  { key: "/inspections", icon: <ScanOutlined />, label: "巡检记录", group: "巡检业务", sub: "扫码巡检台账" },
  { key: "/hazards", icon: <WarningOutlined />, label: "隐患管理", group: "巡检业务", sub: "隐患上报与分级" },
  { key: "/work-orders", icon: <ToolOutlined />, label: "工单管理", group: "巡检业务", sub: "派单、维修与复核" },
  { key: "/device", icon: <CameraOutlined />, label: "设备维保", group: "巡检业务", sub: "设备台账与到期提醒" },
  { key: "/team-report", icon: <SolutionOutlined />, label: "团队报备", group: "增值能力", sub: "研学与团队来访" },
  { key: "/ai-assist", icon: <ThunderboltOutlined />, label: "AI 智能辅助", group: "增值能力", sub: "隐患识别与月报" },
  { key: "/report", icon: <FileTextOutlined />, label: "报表台账", group: "增值能力", sub: "迎检台账导出" },
  { key: "/report-designer", icon: <TableOutlined />, label: "报表设计", group: "增值能力", sub: "自定义模板与字段" },
  { key: "/notifications", icon: <BellOutlined />, label: "消息中心", group: "系统", sub: "系统通知与待办" },
  { key: "/extensions", icon: <AppstoreOutlined />, label: "扩展管理", group: "系统", sub: "插件安装与启停" },
  { key: "/market", icon: <CloudDownloadOutlined />, label: "功能市场", group: "系统", sub: "授权与能力开通" },
  { key: "/settings", icon: <SettingOutlined />, label: "系统设置", group: "系统", sub: "景区信息与巡检规则" },
];

const GROUPS = ["总览", "组织与权限", "巡检业务", "增值能力", "系统"];

export default function AdminLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const logout = useAuthStore((s) => s.logout);
  const [collapsed, setCollapsed] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);

  const current = ENTRIES.find((e) => e.key === location.pathname) ?? ENTRIES[0];

  let userName = "管理员";
  let userRole = "景区管理";
  try {
    const raw = localStorage.getItem("user");
    if (raw) {
      const u = JSON.parse(raw);
      userName = u.real_name || u.username || "管理员";
      userRole = u.is_super_admin ? "超级管理员" : "景区管理";
    }
  } catch {
    /* 忽略解析失败 */
  }

  const handleLogout = () => {
    logout();
    setDrawerOpen(false);
    navigate("/login");
  };

  const go = (key: string) => {
    setDrawerOpen(false);
    navigate(key);
  };

  const renderMenus = (isCollapsed: boolean) => (
    <>
      <div className="sider-scroll">
        {GROUPS.map((group) => (
          <div key={group}>
            {!isCollapsed && <div className="sider-group">{group}</div>}
            <Menu
              className="sider-menu"
              mode="inline"
              theme="dark"
              inlineCollapsed={isCollapsed}
              selectedKeys={[location.pathname]}
              items={ENTRIES.filter((e) => e.group === group).map((e) => ({
                key: e.key,
                icon: e.icon,
                label: e.label,
              }))}
              onClick={({ key }) => go(key)}
            />
          </div>
        ))}
      </div>
      <div className="sider-user">
        <Avatar size={30} style={{ background: "linear-gradient(150deg,#c08a3e,#a5503c)", flex: "none", fontSize: 13 }}>
          {userName.slice(0, 1)}
        </Avatar>
        {!isCollapsed && (
          <div style={{ minWidth: 0, flex: 1 }}>
            <div className="sider-user-name" style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
              {userName}
            </div>
            <div className="sider-user-role">{userRole}</div>
          </div>
        )}
        <Tooltip title="退出登录">
          <Button type="text" size="small" icon={<LogoutOutlined />} onClick={handleLogout} style={{ color: "rgba(244,241,232,.55)" }} />
        </Tooltip>
      </div>
    </>
  );

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider
        className="app-sider desktop-sider"
        width={collapsed ? 72 : 228}
        style={{ position: "fixed", height: "100vh", left: 0, top: 0, overflow: "hidden" }}
      >
        <div className="brand" style={{ padding: collapsed ? 0 : "0 20px", justifyContent: collapsed ? "center" : "flex-start" }}>
          <div className="brand-mark">辰</div>
          {!collapsed && (
            <div className="brand-text">
              <div className="brand-title">辰科景区巡检</div>
              <div className="brand-sub">Safety Ledger</div>
            </div>
          )}
        </div>
        {renderMenus(collapsed)}
      </Sider>

      <Drawer
        placement="left"
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        width={272}
        closable={false}
        styles={{ body: { padding: 0, background: "#1b3a30" } }}
        className="drawer-sider"
      >
        <div className="sider-brand-mobile">
          <div className="brand" style={{ padding: "0 16px", borderBottom: "1px solid rgba(255,255,255,.07)" }}>
            <div className="brand-mark">辰</div>
            <div className="brand-text">
              <div className="brand-title">辰科景区巡检</div>
              <div className="brand-sub">Safety Ledger</div>
            </div>
          </div>
        </div>
        {renderMenus(false)}
      </Drawer>

      <Layout className={`app-shell${collapsed ? " is-collapsed" : ""}`}>
        <Header className="app-header">
          <div className="page-head">
            <div className="page-title">{current.label}</div>
            <div className="page-sub">{current.sub}</div>
          </div>
          <div className="header-actions">
            <Button
              type="text"
              className="mobile-menu-btn"
              icon={<AppstoreOutlined />}
              onClick={() => setDrawerOpen(true)}
              aria-label="打开导航菜单"
            />
            <Tooltip title={collapsed ? "展开侧栏" : "收起侧栏"}>
              <Button
                type="text"
                className="desktop-collapse-btn"
                icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
                onClick={() => setCollapsed((v) => !v)}
                aria-label={collapsed ? "展开侧栏" : "收起侧栏"}
              />
            </Tooltip>
            <Tooltip title="消息中心">
              <Badge dot color="#a5503c" offset={[-2, 2]}>
                <Button type="text" icon={<BellOutlined />} onClick={() => go("/notifications")} />
              </Badge>
            </Tooltip>
            <div className="header-divider" />
            <Button icon={<LogoutOutlined />} onClick={handleLogout}>
              退出
            </Button>
          </div>
        </Header>

        <Content className="app-content topo-bg">
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}
