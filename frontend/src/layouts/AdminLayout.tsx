import { Layout, Menu, theme } from "antd";
import { Outlet, useNavigate, useLocation } from "react-router-dom";
import {FileSearchOutlined, DashboardOutlined, SettingOutlined, TeamOutlined, SafetyOutlined, BellOutlined} from "@ant-design/icons";

const { Header, Sider, Content } = Layout;

const menuItems = [
  { key: "/", icon: <DashboardOutlined />, label: "首页" },
  { key: "/users", icon: <TeamOutlined />, label: "用户管理" },
  { key: "/roles", icon: <SafetyOutlined />, label: "角色权限" },
  { key: "/points", icon: <FileSearchOutlined />, label: "点位管理" },
  { key: "/hazards", icon: <FileSearchOutlined />, label: "隐患管理" },
  { key: "/work-orders", icon: <FileSearchOutlined />, label: "工单管理" },
  { key: "/device", icon: <FileSearchOutlined />, label: "设备维保" },
  { key: "/report", icon: <FileSearchOutlined />, label: "报表台账" },
  { key: "/notifications", icon: <BellOutlined />, label: "消息中心" },
  { key: "/settings", icon: <SettingOutlined />, label: "系统设置" },
];

export default function AdminLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const { token: { colorBgContainer } } = theme.useToken();

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider width={200} style={{ background: colorBgContainer }}>
        <div style={{ height: 48, margin: 16, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 600 }}>
          辰科景区巡检系统
        </div>
        <Menu
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <Layout>
        <Header style={{ background: colorBgContainer, padding: "0 24px" }}>
          <span style={{ fontSize: 16, fontWeight: 500 }}>管理后台</span>
        </Header>
        <Content style={{ margin: 24 }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}
