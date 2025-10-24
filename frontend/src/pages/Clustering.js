import React, { useState, useEffect } from "react";
import {
  Card,
  Row,
  Col,
  Statistic,
  Button,
  Spin,
  message,
  Modal,
  Table,
  Form,
  Select,
} from "antd";
import {
  ClusterOutlined,
  GroupOutlined,
  ReloadOutlined,
  EyeOutlined,
} from "@ant-design/icons";
import {
  PieChart,
  Pie,
  Cell,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { logAIService } from "../services/api";
import "../styles/Clustering.css";

const COLORS = [
  "#0088FE",
  "#00C49F",
  "#FFBB28",
  "#FF8042",
  "#8884D8",
  "#82CA9D",
  "#FFC658",
  "#FF6B9D",
];

const Clustering = () => {
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState(null);
  const [modalVisible, setModalVisible] = useState(false);
  const [selectedCluster, setSelectedCluster] = useState(null);
  const [clusterDetails, setClusterDetails] = useState(null);
  const [detailsLoading, setDetailsLoading] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => {
    // Auto-load on mount with default params
    handleAnalyze({
      parsing_algorithm: "drain",
      clustering_algorithm: "kmeans",
      vectorization_algorithm: "tfidf",
    });
  }, []);

  const handleAnalyze = async (values) => {
    setLoading(true);
    try {
      const response = await logAIService.clustering.analyze(values);

      if (response.data.status === "success") {
        setData(response.data.data);
        message.success(
          `Found ${response.data.data.total_clusters} clusters from ${response.data.data.total_logs} logs`
        );
      } else {
        message.error("Analysis failed");
      }
    } catch (error) {
      message.error(`Error: ${error.response?.data?.message || error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleClusterClick = async (cluster) => {
    setSelectedCluster(cluster);
    setModalVisible(true);
    setDetailsLoading(true);

    try {
      const response = await logAIService.clustering.getClusterDetails(
        cluster.cluster_id
      );

      if (response.data.status === "success") {
        setClusterDetails(response.data.data);
      } else {
        message.error("Failed to load cluster details");
      }
    } catch (error) {
      message.error(`Error: ${error.response?.data?.message || error.message}`);
    } finally {
      setDetailsLoading(false);
    }
  };

  const onFinish = (values) => {
    handleAnalyze(values);
  };

  const prepareClusterData = () => {
    if (!data) return [];
    return data.clusters.map((cluster, index) => ({
      name: `Cluster ${cluster.cluster_id}`,
      value: cluster.size,
      cluster_id: cluster.cluster_id,
      percentage: cluster.percentage,
      color: COLORS[index % COLORS.length],
    }));
  };

  const detailColumns = [
    {
      title: "Timestamp",
      dataIndex: "timestamp",
      key: "timestamp",
      render: (text) => (text ? new Date(text).toLocaleString() : "N/A"),
      width: 200,
    },
    {
      title: "Log Message",
      dataIndex: "logline",
      key: "logline",
      ellipsis: true,
    },
    {
      title: "Parsed Pattern",
      dataIndex: "parsed_logline",
      key: "parsed_logline",
      ellipsis: true,
    },
  ];

  return (
    <div className="clustering-page">
      <div className="page-header">
        <h1 className="page-title">
          <ClusterOutlined /> Log Clustering
        </h1>
        <p className="page-description">
          Group similar logs together using clustering algorithms
        </p>
      </div>

      {/* Configuration Form */}
      <Card className="config-card" title="Configuration">
        <Form
          form={form}
          layout="inline"
          onFinish={onFinish}
          initialValues={{
            parsing_algorithm: "drain",
            clustering_algorithm: "kmeans",
            vectorization_algorithm: "tfidf",
          }}
        >
          <Form.Item name="parsing_algorithm" label="Parsing Algorithm">
            <Select style={{ width: 150 }}>
              <Select.Option value="drain">Drain</Select.Option>
              <Select.Option value="ael">AEL</Select.Option>
              <Select.Option value="iplom">IPLoM</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="clustering_algorithm" label="Clustering Algorithm">
            <Select style={{ width: 150 }}>
              <Select.Option value="kmeans">K-Means</Select.Option>
              <Select.Option value="dbscan">DBSCAN</Select.Option>
              <Select.Option value="birch">BIRCH</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="vectorization_algorithm" label="Vectorization">
            <Select style={{ width: 150 }}>
              <Select.Option value="tfidf">TF-IDF</Select.Option>
              <Select.Option value="word2vec">Word2Vec</Select.Option>
              <Select.Option value="fasttext">FastText</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              icon={<ReloadOutlined />}
              loading={loading}
            >
              Analyze
            </Button>
          </Form.Item>
        </Form>
      </Card>

      {loading ? (
        <div className="loading-spinner">
          <Spin size="large" tip="Clustering logs..." />
        </div>
      ) : data ? (
        <>
          {/* Statistics */}
          <Row gutter={16} style={{ marginBottom: 24 }}>
            <Col span={8}>
              <Card>
                <Statistic
                  title="Total Logs"
                  value={data.total_logs}
                  prefix={<GroupOutlined />}
                  valueStyle={{ color: "#3f8600" }}
                />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic
                  title="Number of Clusters"
                  value={data.total_clusters}
                  prefix={<ClusterOutlined />}
                  valueStyle={{ color: "#1890ff" }}
                />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic
                  title="Largest Cluster"
                  value={`${data.clusters[0]?.percentage || 0}%`}
                  suffix={`(${data.clusters[0]?.size || 0} logs)`}
                  valueStyle={{ color: "#cf1322" }}
                />
              </Card>
            </Col>
          </Row>

          {/* Cluster Distribution */}
          <Row gutter={16} style={{ marginBottom: 24 }}>
            <Col span={12}>
              <Card title="Cluster Distribution" className="chart-container">
                <ResponsiveContainer width="100%" height={400}>
                  <PieChart>
                    <Pie
                      data={prepareClusterData()}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={120}
                      label={(entry) => `${entry.name}: ${entry.value}`}
                      onClick={(entry) => {
                        const cluster = data.clusters.find(
                          (c) => c.cluster_id === entry.cluster_id
                        );
                        if (cluster) handleClusterClick(cluster);
                      }}
                      style={{ cursor: "pointer" }}
                    >
                      {prepareClusterData().map((entry, index) => (
                        <Cell
                          key={`cell-${entry.cluster_id}`}
                          fill={entry.color}
                        />
                      ))}
                    </Pie>
                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </Card>
            </Col>

            <Col span={12}>
              <Card title="Cluster Visualization" className="chart-container">
                <ResponsiveContainer width="100%" height={400}>
                  <ScatterChart>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis
                      type="number"
                      dataKey="cluster_id"
                      name="Cluster ID"
                    />
                    <YAxis type="number" dataKey="size" name="Size" />
                    <Tooltip cursor={{ strokeDasharray: "3 3" }} />
                    <Legend />
                    <Scatter
                      name="Clusters"
                      data={data.clusters.map((c) => ({
                        cluster_id: c.cluster_id,
                        size: c.size,
                      }))}
                      fill="#8884d8"
                      onClick={(entry) => {
                        const cluster = data.clusters.find(
                          (c) => c.cluster_id === entry.cluster_id
                        );
                        if (cluster) handleClusterClick(cluster);
                      }}
                      style={{ cursor: "pointer" }}
                    />
                  </ScatterChart>
                </ResponsiveContainer>
              </Card>
            </Col>
          </Row>

          {/* Clusters Table */}
          <Card title="All Clusters" className="clusters-table">
            <Table
              dataSource={data.clusters}
              rowKey="cluster_id"
              pagination={{ pageSize: 10 }}
              columns={[
                {
                  title: "Cluster ID",
                  dataIndex: "cluster_id",
                  key: "cluster_id",
                  sorter: (a, b) => a.cluster_id - b.cluster_id,
                  width: "15%",
                },
                {
                  title: "Size",
                  dataIndex: "size",
                  key: "size",
                  sorter: (a, b) => a.size - b.size,
                  width: "15%",
                },
                {
                  title: "Percentage",
                  dataIndex: "percentage",
                  key: "percentage",
                  render: (val) => `${val}%`,
                  sorter: (a, b) => a.percentage - b.percentage,
                  width: "15%",
                },
                {
                  title: "Top Patterns",
                  dataIndex: "top_patterns",
                  key: "top_patterns",
                  render: (patterns) => patterns.join(", "),
                  ellipsis: true,
                  width: "40%",
                },
                {
                  title: "Action",
                  key: "action",
                  render: (_, record) => (
                    <Button
                      type="link"
                      icon={<EyeOutlined />}
                      onClick={() => handleClusterClick(record)}
                    >
                      View Details
                    </Button>
                  ),
                  width: "15%",
                },
              ]}
            />
          </Card>
        </>
      ) : (
        <Card>
          <div style={{ textAlign: "center", padding: "40px" }}>
            <p>Click "Analyze" to start clustering analysis</p>
          </div>
        </Card>
      )}

      {/* Cluster Details Modal */}
      <Modal
        title={`Cluster ${selectedCluster?.cluster_id} Details`}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        width={1200}
        footer={[
          <Button key="close" onClick={() => setModalVisible(false)}>
            Close
          </Button>,
        ]}
      >
        {detailsLoading ? (
          <div style={{ textAlign: "center", padding: "40px" }}>
            <Spin tip="Loading details..." />
          </div>
        ) : clusterDetails ? (
          <>
            <p>
              <strong>Total Logs in Cluster:</strong>{" "}
              {clusterDetails.total_count}
            </p>
            <Table
              dataSource={clusterDetails.logs}
              columns={detailColumns}
              rowKey={(record, index) => index}
              pagination={{ pageSize: 20 }}
              scroll={{ x: true }}
            />
          </>
        ) : null}
      </Modal>
    </div>
  );
};

export default Clustering;
