import React from "react";
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";
import { Layout, Menu } from "antd";
import {
  FileTextOutlined,
  ClusterOutlined,
  AlertOutlined,
} from "@ant-design/icons";
import "./App.css";

// Import pages
import Summarization from "./pages/Summarization";
import Clustering from "./pages/Clustering";
import AnomalyDetection from "./pages/AnomalyDetection";

const { Header, Content, Footer } = Layout;

function App() {
  const [current, setCurrent] = React.useState("summarization");

  const menuItems = [
    {
      key: "summarization",
      icon: <FileTextOutlined />,
      label: "Log Summarization",
      path: "/summarization",
    },
    {
      key: "clustering",
      icon: <ClusterOutlined />,
      label: "Clustering",
      path: "/clustering",
    },
    {
      key: "anomaly-detection",
      icon: <AlertOutlined />,
      label: "Anomaly Detection",
      path: "/anomaly-detection",
    },
  ];

  return (
    <Router>
      <Layout className="app-container">
        <Header
          style={{
            position: "sticky",
            top: 0,
            zIndex: 1,
            width: "100%",
            display: "flex",
            alignItems: "center",
          }}
        >
          <div
            className="logo"
            style={{
              color: "white",
              fontSize: "20px",
              fontWeight: "bold",
              marginRight: "50px",
            }}
          >
            LogAI
          </div>
          <Menu
            theme="dark"
            mode="horizontal"
            selectedKeys={[current]}
            items={menuItems.map((item) => ({
              key: item.key,
              icon: item.icon,
              label: (
                <a
                  href={item.path}
                  onClick={(e) => {
                    e.preventDefault();
                    setCurrent(item.key);
                  }}
                >
                  {item.label}
                </a>
              ),
            }))}
            style={{ flex: 1, minWidth: 0 }}
          />
        </Header>
        <Content className="content-wrapper">
          <Routes>
            <Route
              path="/"
              element={<Navigate to="/summarization" replace />}
            />
            <Route path="/summarization" element={<Summarization />} />
            <Route path="/clustering" element={<Clustering />} />
            <Route path="/anomaly-detection" element={<AnomalyDetection />} />
          </Routes>
        </Content>
        <Footer style={{ textAlign: "center" }}>
          LogAI ©2025 - Changelog Analysis Tool
        </Footer>
      </Layout>
    </Router>
  );
}

export default App;
