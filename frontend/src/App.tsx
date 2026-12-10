import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import AdminLayout from "./layouts/AdminLayout";
import Users from "./pages/Users";
import Roles from "./pages/Roles";
import Points from "./pages/Points";
import Hazards from "./pages/Hazards";
import WorkOrders from "./pages/WorkOrders";
import Device from "./pages/Device";
import Report from "./pages/Report";
import Notifications from "./pages/Notifications";
import Settings from "./pages/Settings";
import Placeholder from "./pages/Placeholder";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<AdminLayout />}>
          <Route index element={<Placeholder title="首页" />} />
          <Route path="users" element={<Users />} />
          <Route path="roles" element={<Roles />} />
          <Route path="points" element={<Points />} />
          <Route path="hazards" element={<Hazards />} />
          <Route path="work-orders" element={<WorkOrders />} />
          <Route path="device" element={<Device />} />
          <Route path="report" element={<Report />} />
          <Route path="notifications" element={<Notifications />} />
          <Route path="settings" element={<Settings />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
