import { useState, useEffect } from "react";
import { Table, Button, Modal, Form, Input, Space, message, Popconfirm, Tree } from "antd";
import { PlusOutlined } from "@ant-design/icons";
import client from "../api/client";

interface RoleItem {
  id: number;
  code: string;
  name: string;
  is_builtin: boolean;
  permissions: string[];
}

export default function RolesPage() {
  const [roles, setRoles] = useState<RoleItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editRole, setEditRole] = useState<RoleItem | null>(null);
  const [permModalOpen, setPermModalOpen] = useState(false);
  const [currentRole, setCurrentRole] = useState<RoleItem | null>(null);
  const [allPerms, setAllPerms] = useState<{ id: number; code: string; name: string; module: string }[]>([]);
  const [checkedKeys, setCheckedKeys] = useState<string[]>([]);
  const [form] = Form.useForm();

  const fetchRoles = async () => {
    setLoading(true);
    try {
      const { data } = await client.get(`/roles`);
      setRoles(data.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchRoles(); }, []);

  const handleAdd = () => {
    setEditRole(null);
    form.resetFields();
    setModalOpen(true);
  };

  const handleEdit = (record: RoleItem) => {
    setEditRole(record);
    form.setFieldsValue(record);
    setModalOpen(true);
  };

  const handleSubmit = async () => {
    const values = await form.validateFields();
    if (editRole) {
      await client.put(`/roles/${editRole.id}`, values);
      message.success("更新成功");
    } else {
      await client.post(`/roles`, values);
      message.success("创建成功");
    }
    setModalOpen(false);
    fetchRoles();
  };

  const handleDelete = async (id: number) => {
    await client.delete(`/roles/${id}`);
    message.success("删除成功");
    fetchRoles();
  };

  const openPermModal = async (role: RoleItem) => {
    setCurrentRole(role);
    setCheckedKeys(role.permissions);
    const { data } = await client.get(`/permissions`);
    setAllPerms(data.data);
    setPermModalOpen(true);
  };

  const handleAssignPerms = async () => {
    if (!currentRole) return;
    await client.put(`/roles/${currentRole.id}/permissions`, checkedKeys);
    message.success("权限已更新");
    setPermModalOpen(false);
    fetchRoles();
  };

  const treeData = allPerms.map((p) => ({
    key: p.code,
    title: `${p.name} (${p.code})`,
  }));

  const columns = [
    { title: "ID", dataIndex: "id", width: 60 },
    { title: "角色编码", dataIndex: "code" },
    { title: "角色名称", dataIndex: "name" },
    {
      title: "内置", dataIndex: "is_builtin",
      render: (v: boolean) => v ? "是" : "否",
    },
    { title: "权限数", dataIndex: "permissions", render: (v: string[]) => v?.length || 0 },
    {
      title: "操作", key: "action", width: 200,
      render: (_: unknown, record: RoleItem) => (
        <Space>
          <Button size="small" onClick={() => handleEdit(record)}>编辑</Button>
          <Button size="small" onClick={() => openPermModal(record)}>分配权限</Button>
          {!record.is_builtin && (
            <Popconfirm title="确认删除？" onConfirm={() => handleDelete(record.id)}>
              <Button size="small" danger>删除</Button>
            </Popconfirm>
          )}
        </Space>
      ),
    },
  ];

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>新增角色</Button>
      </div>
      <Table rowKey="id" columns={columns} dataSource={roles} loading={loading} pagination={false} />
      <Modal
        title={editRole ? "编辑角色" : "新增角色"}
        open={modalOpen}
        onOk={handleSubmit}
        onCancel={() => setModalOpen(false)}
      >
        <Form form={form} layout="vertical">
          {!editRole && (
            <Form.Item name="code" label="角色编码" rules={[{ required: true, min: 2, max: 64 }]}>
              <Input />
            </Form.Item>
          )}
          <Form.Item name="name" label="角色名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
        </Form>
      </Modal>
      <Modal
        title={`分配权限 - ${currentRole?.name || ""}`}
        open={permModalOpen}
        onOk={handleAssignPerms}
        onCancel={() => setPermModalOpen(false)}
        width={500}
      >
        <Tree
          checkable
          checkedKeys={checkedKeys}
          onCheck={(keys: string[]) => setCheckedKeys(keys as string[])}
          treeData={treeData}
        />
      </Modal>
    </div>
  );
}
