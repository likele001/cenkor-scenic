import { useState, useEffect } from "react";
import { Table, Button, Modal, Form, Input, Space, message, Tag, Popconfirm } from "antd";
import { PlusOutlined, ReloadOutlined } from "@ant-design/icons";
import client from "../api/client";

interface UserItem {
  id: number;
  username: string;
  real_name: string | null;
  phone: string | null;
  status: number;
  last_login_at: string | null;
}

export default function UserPage() {
  const [users, setUsers] = useState<UserItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editUser, setEditUser] = useState<UserItem | null>(null);
  const [form] = Form.useForm();

  const fetchUsers = async (p = page) => {
    setLoading(true);
    try {
      const { data } = await client.get(`/users`, { params: { page: p, size: 20 } });
      setUsers(data.data.list);
      setTotal(data.data.total);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchUsers(); }, [page]);

  const handleAdd = () => {
    setEditUser(null);
    form.resetFields();
    setModalOpen(true);
  };

  const handleEdit = (record: UserItem) => {
    setEditUser(record);
    form.setFieldsValue(record);
    setModalOpen(true);
  };

  const handleSubmit = async () => {
    const values = await form.validateFields();
    if (editUser) {
      await client.put(`/users/${editUser.id}`, values);
      message.success("更新成功");
    } else {
      await client.post(`/users`, values);
      message.success("创建成功");
    }
    setModalOpen(false);
    fetchUsers();
  };

  const handleDelete = async (id: number) => {
    await client.delete(`/users/${id}`);
    message.success("删除成功");
    fetchUsers();
  };

  const handleResetPwd = async (id: number) => {
    const values = await form.validateFields(["newPassword"]);
    Modal.confirm({
      title: "确认重置密码？",
      content: "密码将重置为新密码",
      onOk: async () => {
        await client.post(`/users/${id}/reset-password`, { new_password: values.newPassword });
        message.success("密码已重置");
      },
    });
  };

  const columns = [
    { title: "ID", dataIndex: "id", width: 60 },
    { title: "用户名", dataIndex: "username" },
    { title: "姓名", dataIndex: "real_name" },
    { title: "手机号", dataIndex: "phone" },
    {
      title: "状态", dataIndex: "status",
      render: (v: number) => v === 1 ? <Tag color="green">启用</Tag> : <Tag color="red">禁用</Tag>,
    },
    { title: "最后登录", dataIndex: "last_login_at", render: (v: string | null) => v || "-" },
    {
      title: "操作", key: "action", width: 200,
      render: (_: unknown, record: UserItem) => (
        <Space>
          <Button size="small" onClick={() => handleEdit(record)}>编辑</Button>
          <Button size="small" onClick={() => handleResetPwd(record.id)}>重置密码</Button>
          <Popconfirm title="确认删除？" onConfirm={() => handleDelete(record.id)}>
            <Button size="small" danger>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <div style={{ marginBottom: 16, display: "flex", justifyContent: "space-between" }}>
        <Button icon={<ReloadOutlined />} onClick={() => fetchUsers()}>刷新</Button>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>新增用户</Button>
      </div>
      <Table
        rowKey="id"
        columns={columns}
        dataSource={users}
        loading={loading}
        pagination={{ current: page, total, pageSize: 20, onChange: setPage }}
      />
      <Modal
        title={editUser ? "编辑用户" : "新增用户"}
        open={modalOpen}
        onOk={handleSubmit}
        onCancel={() => setModalOpen(false)}
      >
        <Form form={form} layout="vertical">
          {!editUser && (
            <>
              <Form.Item name="username" label="用户名" rules={[{ required: true, min: 2, max: 64 }]}>
                <Input />
              </Form.Item>
              <Form.Item name="password" label="密码" rules={[{ required: true, min: 6 }]}>
                <Input.Password />
              </Form.Item>
            </>
          )}
          <Form.Item name="real_name" label="姓名">
            <Input />
          </Form.Item>
          <Form.Item name="phone" label="手机号">
            <Input />
          </Form.Item>
          {editUser && (
            <Form.Item name="status" label="状态">
              <Input type="number" />
            </Form.Item>
          )}
        </Form>
      </Modal>
    </div>
  );
}
