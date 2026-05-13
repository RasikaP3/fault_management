print("Starting MongoDB NOC Database Setup...");

const DB_NAME = "noc_alarm_system";
db = db.getSiblingDB(DB_NAME);

db.dropDatabase();
print("Database cleared");

// Collections
db.createCollection("alarms");
db.createCollection("devices");
db.createCollection("topology");
db.createCollection("services");
db.createCollection("customers");
db.createCollection("engineers");
db.createCollection("shift_schedule");
db.createCollection("raw_events");
db.createCollection("enriched_events");

print("Collections created");

// Devices
db.devices.insertMany([
  {
    device_id: "core-1",
    device_name: "core-1",
    hostname: "core-1.lab.local",
    device_role: "core",
    type: "router",
    ip: "10.0.0.1",
    vendor: "Cisco",
    model: "ASR9000",
    location: "DC1"
  },
  {
    device_id: "agg-1",
    device_name: "agg-1",
    hostname: "agg-1.lab.local",
    device_role: "aggregation",
    type: "router",
    ip: "10.0.0.2",
    vendor: "Juniper",
    model: "MX480",
    location: "DC1"
  },
  {
    device_id: "agg-2",
    device_name: "agg-2",
    hostname: "agg-2.lab.local",
    device_role: "aggregation",
    type: "router",
    ip: "10.0.0.3",
    vendor: "Juniper",
    model: "MX480",
    location: "DC1"
  },
  {
    device_id: "acc-1",
    device_name: "acc-1",
    hostname: "acc-1.lab.local",
    device_role: "access",
    type: "switch",
    ip: "10.0.0.4",
    vendor: "Cisco",
    model: "Nexus9000",
    location: "DC1"
  },
  {
    device_id: "acc-2",
    device_name: "acc-2",
    hostname: "acc-2.lab.local",
    device_role: "access",
    type: "switch",
    ip: "10.0.0.5",
    vendor: "Cisco",
    model: "Nexus9000",
    location: "DC1"
  },
  {
    device_id: "acc-3",
    device_name: "acc-3",
    hostname: "acc-3.lab.local",
    device_role: "access",
    type: "switch",
    ip: "10.0.0.6",
    vendor: "Cisco",
    model: "Nexus9000",
    location: "DC2"
  },
  {
    device_id: "acc-4",
    device_name: "acc-4",
    hostname: "acc-4.lab.local",
    device_role: "access",
    type: "switch",
    ip: "10.0.0.7",
    vendor: "Cisco",
    model: "Nexus9000",
    location: "DC2"
  },

  // Edge devices from synthetic fault-generation
  {
    device_id: "s1",
    device_name: "s1",
    hostname: "s1.lab.local",
    device_role: "edge",
    type: "server",
    ip: "10.0.1.1",
    vendor: "Dell",
    model: "PowerEdge",
    location: "DC1"
  },
  {
    device_id: "s2",
    device_name: "s2",
    hostname: "s2.lab.local",
    device_role: "edge",
    type: "server",
    ip: "10.0.1.2",
    vendor: "Dell",
    model: "PowerEdge",
    location: "DC1"
  },
  {
    device_id: "s3",
    device_name: "s3",
    hostname: "s3.lab.local",
    device_role: "edge",
    type: "server",
    ip: "10.0.1.3",
    vendor: "HP",
    model: "ProLiant",
    location: "DC1"
  },
  {
    device_id: "s4",
    device_name: "s4",
    hostname: "s4.lab.local",
    device_role: "edge",
    type: "server",
    ip: "10.0.1.4",
    vendor: "HP",
    model: "ProLiant",
    location: "DC1"
  },
  {
    device_id: "s5",
    device_name: "s5",
    hostname: "s5.lab.local",
    device_role: "edge",
    type: "server",
    ip: "10.0.1.5",
    vendor: "Dell",
    model: "PowerEdge",
    location: "DC2"
  },
  {
    device_id: "s6",
    device_name: "s6",
    hostname: "s6.lab.local",
    device_role: "edge",
    type: "server",
    ip: "10.0.1.6",
    vendor: "Dell",
    model: "PowerEdge",
    location: "DC2"
  },
  {
    device_id: "pc1",
    device_name: "pc1",
    hostname: "pc1.lab.local",
    device_role: "edge",
    type: "endpoint",
    ip: "10.0.2.1",
    vendor: "Lenovo",
    model: "ThinkCentre",
    location: "Branch-1"
  },
  {
    device_id: "pc2",
    device_name: "pc2",
    hostname: "pc2.lab.local",
    device_role: "edge",
    type: "endpoint",
    ip: "10.0.2.2",
    vendor: "Lenovo",
    model: "ThinkCentre",
    location: "Branch-1"
  },
  {
    device_id: "pc3",
    device_name: "pc3",
    hostname: "pc3.lab.local",
    device_role: "edge",
    type: "endpoint",
    ip: "10.0.2.3",
    vendor: "HP",
    model: "EliteDesk",
    location: "Branch-2"
  },
  {
    device_id: "pc4",
    device_name: "pc4",
    hostname: "pc4.lab.local",
    device_role: "edge",
    type: "endpoint",
    ip: "10.0.2.4",
    vendor: "HP",
    model: "EliteDesk",
    location: "Branch-2"
  },
  {
    device_id: "pc5",
    device_name: "pc5",
    hostname: "pc5.lab.local",
    device_role: "edge",
    type: "endpoint",
    ip: "10.0.2.5",
    vendor: "Dell",
    model: "OptiPlex",
    location: "Branch-3"
  },
  {
    device_id: "pc6",
    device_name: "pc6",
    hostname: "pc6.lab.local",
    device_role: "edge",
    type: "endpoint",
    ip: "10.0.2.6",
    vendor: "Dell",
    model: "OptiPlex",
    location: "Branch-3"
  }
]);

print("Devices inserted");

// Topology
db.topology.insertMany([
  { source: "core-1", destination: "agg-1", link_type: "fiber", bandwidth: "100G" },
  { source: "core-1", destination: "agg-2", link_type: "fiber", bandwidth: "100G" },

  { source: "agg-1", destination: "acc-1", link_type: "fiber", bandwidth: "40G" },
  { source: "agg-1", destination: "acc-2", link_type: "fiber", bandwidth: "40G" },

  { source: "agg-2", destination: "acc-3", link_type: "fiber", bandwidth: "40G" },
  { source: "agg-2", destination: "acc-4", link_type: "fiber", bandwidth: "40G" },

  { source: "acc-1", destination: "s1", link_type: "ethernet", bandwidth: "10G" },
  { source: "acc-1", destination: "pc1", link_type: "ethernet", bandwidth: "1G" },
  { source: "acc-1", destination: "s2", link_type: "ethernet", bandwidth: "10G" },

  { source: "acc-2", destination: "s3", link_type: "ethernet", bandwidth: "10G" },
  { source: "acc-2", destination: "s4", link_type: "ethernet", bandwidth: "10G" },
  { source: "acc-2", destination: "pc2", link_type: "ethernet", bandwidth: "1G" },

  { source: "acc-3", destination: "pc3", link_type: "ethernet", bandwidth: "1G" },
  { source: "acc-3", destination: "s5", link_type: "ethernet", bandwidth: "10G" },
  { source: "acc-3", destination: "pc4", link_type: "ethernet", bandwidth: "1G" },

  { source: "acc-4", destination: "s6", link_type: "ethernet", bandwidth: "10G" },
  { source: "acc-4", destination: "pc5", link_type: "ethernet", bandwidth: "1G" },
  { source: "acc-4", destination: "pc6", link_type: "ethernet", bandwidth: "1G" }
]);

print("Topology inserted");

// Services
db.services.insertMany([
  {
    service_id: "svc-001",
    service_name: "Internet Banking",
    criticality: "P1",
    devices: ["core-1", "agg-1", "acc-1", "s1", "s2"]
  },
  {
    service_id: "svc-002",
    service_name: "Mobile Banking",
    criticality: "P1",
    devices: ["core-1", "agg-1", "acc-2", "s3", "s4"]
  },
  {
    service_id: "svc-003",
    service_name: "UPI Payments",
    criticality: "P1",
    devices: ["core-1", "agg-2", "acc-3", "s5"]
  },
  {
    service_id: "svc-004",
    service_name: "ATM Network",
    criticality: "P2",
    devices: ["core-1", "agg-2", "acc-4", "s6"]
  },
  {
    service_id: "svc-005",
    service_name: "Branch LAN",
    criticality: "P3",
    devices: ["acc-1", "acc-2", "pc1", "pc2"]
  },
  {
    service_id: "svc-006",
    service_name: "Branch User Access",
    criticality: "P3",
    devices: ["acc-3", "acc-4", "pc3", "pc4", "pc5", "pc6"]
  }
]);

print("Services inserted");

// Customers
db.customers.insertMany([
  {
    customer_id: "cust-001",
    customer_name: "Retail Banking Users",
    service_id: "svc-001",
    customer_count: 5000
  },
  {
    customer_id: "cust-002",
    customer_name: "Mobile App Users",
    service_id: "svc-002",
    customer_count: 10000
  },
  {
    customer_id: "cust-003",
    customer_name: "UPI Merchants",
    service_id: "svc-003",
    customer_count: 15000
  },
  {
    customer_id: "cust-004",
    customer_name: "ATM Customers",
    service_id: "svc-004",
    customer_count: 3000
  },
  {
    customer_id: "cust-005",
    customer_name: "Branch Users",
    service_id: "svc-005",
    customer_count: 800
  },
  {
    customer_id: "cust-006",
    customer_name: "Corporate Branch Users",
    service_id: "svc-006",
    customer_count: 1200
  }
]);

print("Customers inserted");

// Engineers
db.engineers.insertMany([
  {
    engineer_id: "eng-001",
    name: "Amit Sharma",
    level: "L1",
    skills: ["router", "switch", "server"],
    location: "DC1",
    status: "available"
  },
  {
    engineer_id: "eng-002",
    name: "Priya Nair",
    level: "L2",
    skills: ["router", "switch", "topology"],
    location: "DC1",
    status: "available"
  },
  {
    engineer_id: "eng-003",
    name: "Rahul Patil",
    level: "L2",
    skills: ["server", "endpoint", "hardware"],
    location: "DC2",
    status: "available"
  },
  {
    engineer_id: "eng-004",
    name: "Sneha Kulkarni",
    level: "L3",
    skills: ["major incident", "network", "routing"],
    location: "DC2",
    status: "available"
  }
]);

print("Engineers inserted");

// Shift Schedule
db.shift_schedule.insertMany([
  {
    shift_id: "shift-001",
    engineer_id: "eng-001",
    shift: "morning",
    start_time: "06:00",
    end_time: "14:00",
    active: true
  },
  {
    shift_id: "shift-002",
    engineer_id: "eng-002",
    shift: "afternoon",
    start_time: "14:00",
    end_time: "22:00",
    active: true
  },
  {
    shift_id: "shift-003",
    engineer_id: "eng-003",
    shift: "night",
    start_time: "22:00",
    end_time: "06:00",
    active: true
  },
  {
    shift_id: "shift-004",
    engineer_id: "eng-004",
    shift: "on-call",
    start_time: "00:00",
    end_time: "23:59",
    active: true
  }
]);

print("Engineers and shifts inserted");

// Indexes
db.devices.createIndex({ device_name: 1 }, { unique: true });
db.topology.createIndex({ source: 1 });
db.topology.createIndex({ destination: 1 });
db.services.createIndex({ devices: 1 });
db.customers.createIndex({ service_id: 1 });
db.raw_events.createIndex({ alarm_id: 1 });
db.enriched_events.createIndex({ alarm_id: 1 });
db.alarms.createIndex({ alarm_id: 1 });

print("Indexes created");

print("Validation:");
print("Devices Count:", db.devices.countDocuments());
print("Topology Count:", db.topology.countDocuments());
print("Services Count:", db.services.countDocuments());
print("Customers Count:", db.customers.countDocuments());

print("NOC Database Setup Completed");