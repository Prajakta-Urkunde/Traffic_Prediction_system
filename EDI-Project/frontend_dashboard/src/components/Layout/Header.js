import React from 'react';
import { Layout, Typography, Space, Badge, Button } from 'antd';
import { BellOutlined, ReloadOutlined } from '@ant-design/icons';

const { Header: AntHeader } = Layout;
const { Title } = Typography;

const Header = () => {
  const handleRefresh = () => {
    window.location.reload();
  };

  return (
    <AntHeader
      style={{
        padding: '0 24px',
        background: '#fff',
        borderBottom: '1px solid #f0f0f0',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        marginLeft: 250, // Account for sidebar width
      }}
    >
      <div>
        <Title level={4} style={{ margin: 0, color: '#1890ff' }}>
          Intelligent Traffic Management System
        </Title>
      </div>
      
      <Space size="large">
        <div className="real-time-indicator">
          Live Data
        </div>
        
        <Badge count={5} size="small">
          <Button
            type="text"
            icon={<BellOutlined style={{ fontSize: '18px' }} />}
            onClick={() => console.log('Notifications clicked')}
          />
        </Badge>
        
        <Button
          type="text"
          icon={<ReloadOutlined />}
          onClick={handleRefresh}
          title="Refresh Data"
        >
          Refresh
        </Button>
      </Space>
    </AntHeader>
  );
};

export default Header;
