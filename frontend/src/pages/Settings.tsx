import { useState, useEffect } from "react";
import { Card, Tabs, Form, Input, InputNumber, Switch, Button, message, Descriptions, Tag, Table } from "antd";
import { SaveOutlined } from "@ant-design/icons";
import client from "../api/client";

interface ScenicInfo {
  scenic_name: string;
  address: string;
  leader: string;
  phone: string;
  logo_file_id: string | null;
}

interface InspectionRule {
  gps_enabled: boolean;
  gps_radius_meters: number;
  photo_required: boolean;
  inspection_cycle_days: number;
  work_order_deadline_hours: number;
  device_expiring_alert_days: number;
}

interface StorageConfig {
  storage_type: string;
  s3_endpoint: string | null;
  s3_bucket: string | null;
  backup_enabled: boolean;
  backup_keep_days: number;
}

interface Extension {
  ext_id: string;
  customer: string | null;
  expire_at: string | null;
  status: string;
  enabled: boolean;
}

interface VersionInfo {
  app_name: string;
  version: string;
  db_version: string;
  upgrade_available: boolean;
  upgrade_message: string;
}

export default function SettingsPage() {
  const [activeTab, setActiveTab] = useState("scenic");
  const [scenicForm] = Form.useForm<ScenicInfo>();
  const [ruleForm] = Form.useForm<InspectionRule>();
  const [storageForm] = Form.useForm<StorageConfig>();
  const [extensions, setExtensions] = useState<Extension[]>([]);
  const [versionInfo, setVersionInfo] = useState<VersionInfo | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    client.get("/settings/scenic-info").then(res => scenicForm.setFieldsValue(res.data.data));
    client.get("/settings/inspection-rules").then(res => ruleForm.setFieldsValue(res.data.data));
    client.get("/settings/storage").then(res => storageForm.setFieldsValue(res.data.data));
    client.get("/extensions").then(res => setExtensions(res.data.data));
    client.get("/system/version").then(res => setVersionInfo(res.data.data));
  }, []);

  const handleSaveScenic = async () => {
    const values = await scenicForm.validateFields();
    setSaving(true);
    try {
      await client.put("/settings/scenic-info", values);
      message.success("保存成功");
    } catch (e: unknown) {
      const msg = (e as { response?: { data?: { msg?: string } } })?.response?.data?.msg;
      message.error(msg || "保存失败");
    } finally {
      setSaving(false);
    }
  };

  const handleSaveRules = async () => {
    const values = await ruleForm.validateFields();
    setSaving(true);
    try {
      await client.put("/settings/inspection-rules", values);
      message.success("保存成功");
    } catch (e: unknown) {
      const msg = (e as { response?: { data?: { msg?: string } } })?.response?.data?.msg;
      message.error(msg || "保存失败");
    } finally {
      setSaving(false);
    }
  };

  const handleSaveStorage = async () => {
    const values = await storageForm.validateFields();
    setSaving(true);
    try {
      await client.put("/settings/storage", values);
      message.success("保存成功");
    } catch (e: unknown) {
      const msg = (e as { response?: { data?: { msg?: string } } })?.response?.data?.msg;
      message.error(msg || "保存失败");
    } finally {
      setSaving(false);
    }
  };

  const handleToggleExt = async (extId: string, enabled: boolean) => {
    await client.post(`/extensions/${extId}/toggle?enabled=${enabled}`);
    message.success(enabled ? "已启用" : "已停用");
    const res = await client.get("/extensions");
    setExtensions(res.data.data);
  };

  return (
    <Card title="系统设置">
      <Tabs activeKey={activeTab} onChange={setActiveTab} items={[
        {
          key: "scenic",
          label: "景区信息",
          children: (
            <Form form={scenicForm} layout="vertical" style={{ maxWidth: 600 }}>
              <Form.Item name="scenic_name" label="景区名称" rules={[{ required: true }]}>
                <Input placeholder="如：XX景区" />
              </Form.Item>
              <Form.Item name="address" label="景区地址">
                <Input />
              </Form.Item>
              <Form.Item name="leader" label="负责人">
                <Input />
              </Form.Item>
              <Form.Item name="phone" label="联系电话">
                <Input />
              </Form.Item>
              <Form.Item name="logo_file_id" label="Logo文件ID">
                <Input placeholder="上传Logo后填入file_id" />
              </Form.Item>
              <Button type="primary" icon={<SaveOutlined />} onClick={handleSaveScenic} loading={saving}>
                保存
              </Button>
            </Form>
          ),
        },
        {
          key: "rules",
          label: "巡检规则",
          children: (
            <Form form={ruleForm} layout="vertical" style={{ maxWidth: 600 }}>
              <Form.Item name="gps_enabled" label="GPS校验" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name="gps_radius_meters" label="GPS半径（米）">
                <InputNumber min={10} max={500} style={{ width: "100%" }} />
              </Form.Item>
              <Form.Item name="photo_required" label="照片必传" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name="inspection_cycle_days" label="巡检周期（天）">
                <InputNumber min={1} max={365} style={{ width: "100%" }} />
              </Form.Item>
              <Form.Item name="work_order_deadline_hours" label="工单时限（小时）">
                <InputNumber min={1} max={720} style={{ width: "100%" }} />
              </Form.Item>
              <Form.Item name="device_expiring_alert_days" label="设备到期预警（天）">
                <InputNumber min={1} max={365} style={{ width: "100%" }} />
              </Form.Item>
              <Button type="primary" icon={<SaveOutlined />} onClick={handleSaveRules} loading={saving}>
                保存
              </Button>
            </Form>
          ),
        },
        {
          key: "storage",
          label: "存储配置",
          children: (
            <Form form={storageForm} layout="vertical" style={{ maxWidth: 600 }}>
              <Form.Item name="storage_type" label="存储类型">
                <Input placeholder="local / s3" />
              </Form.Item>
              <Form.Item name="s3_endpoint" label="S3 Endpoint">
                <Input placeholder="对象存储时填写" />
              </Form.Item>
              <Form.Item name="s3_bucket" label="S3 Bucket">
                <Input placeholder="对象存储时填写" />
              </Form.Item>
              <Form.Item name="backup_enabled" label="自动备份" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name="backup_keep_days" label="备份保留天数">
                <InputNumber min={1} max={365} style={{ width: "100%" }} />
              </Form.Item>
              <Button type="primary" icon={<SaveOutlined />} onClick={handleSaveStorage} loading={saving}>
                保存
              </Button>
            </Form>
          ),
        },
        {
          key: "extensions",
          label: "扩展包管理",
          children: (
            <Table
              rowKey="ext_id"
              dataSource={extensions}
              pagination={false}
              columns={[
                { title: "扩展ID", dataIndex: "ext_id", key: "ext_id", width: 200 },
                { title: "客户", dataIndex: "customer", key: "customer", width: 150,
                  render: (v: string | null) => v || "-" },
                { title: "到期时间", dataIndex: "expire_at", key: "expire_at", width: 180,
                  render: (v: string | null) => v ? new Date(v).toLocaleDateString("zh-CN") : "永久" },
                { title: "状态", dataIndex: "status", key: "status", width: 100,
                  render: (v: string) => <Tag color={v === "active" ? "green" : "red"}>{v === "active" ? "有效" : "已停用"}</Tag> },
                { title: "操作", key: "action", width: 100,
                  render: (_: unknown, record: Extension) => (
                    <Button size="small" onClick={() => handleToggleExt(record.ext_id, !record.enabled)}>
                      {record.enabled ? "停用" : "启用"}
                    </Button>
                  ) },
              ]}
            />
          ),
        },
        {
          key: "version",
          label: "版本信息",
          children: versionInfo ? (
            <Descriptions column={1} bordered size="small" style={{ maxWidth: 600 }}>
              <Descriptions.Item label="系统名称">{versionInfo.app_name}</Descriptions.Item>
              <Descriptions.Item label="应用版本">{versionInfo.version}</Descriptions.Item>
              <Descriptions.Item label="数据库版本">{versionInfo.db_version}</Descriptions.Item>
              <Descriptions.Item label="升级提示">
                <Tag color={versionInfo.upgrade_available ? "orange" : "green"}>{versionInfo.upgrade_message}</Tag>
              </Descriptions.Item>
            </Descriptions>
          ) : <div>加载中...</div>,
        },
      ]} />
    </Card>
  );
}
