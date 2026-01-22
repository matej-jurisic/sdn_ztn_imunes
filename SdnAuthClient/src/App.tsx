import {
    Alert,
    Button,
    Container,
    Group,
    Modal,
    NumberInput,
    Select,
    Stack,
    Tabs,
    TextInput,
    Title,
} from "@mantine/core";
import {
    IconAlertCircle,
    IconDevices,
    IconFolder,
    IconShield,
    IconUsers,
} from "@tabler/icons-react";
import { useEffect, useState } from "react";
import Devices from "./components/Devices";
import Policies from "./components/Policies";
import Resources from "./components/Resources";
import Users from "./components/Users";
import type { Device } from "./types/Device";
import type { Policy } from "./types/Policy";
import type { Resource, ResourceType } from "./types/Resource";
import type { DataResult, Result } from "./types/Result";
import type { User } from "./types/User";

export const API_BASE = "http://192.168.100.200:8080/api";

const resourceTypeLabels: Record<ResourceType, string> = {
    Host: "Host",
    Subnet: "Subnet",
    VLAN: "VLAN",
    Application: "Application",
};

function App() {
    const [users, setUsers] = useState<User[]>([]);
    const [devices, setDevices] = useState<Device[]>([]);
    const [resources, setResources] = useState<Resource[]>([]);
    const [policies, setPolicies] = useState<Policy[]>([]);
    const [activeTab, setActiveTab] = useState<string>("users");

    // Modal states
    const [userModalOpen, setUserModalOpen] = useState(false);
    const [deviceModalOpen, setDeviceModalOpen] = useState(false);
    const [resourceModalOpen, setResourceModalOpen] = useState(false);
    const [policyModalOpen, setPolicyModalOpen] = useState(false);
    const [checkModalOpen, setCheckModalOpen] = useState(false);
    const [assignDeviceModalOpen, setAssignDeviceModalOpen] = useState(false);

    // Form states
    const [newUser, setNewUser] = useState({ name: "", role: "" });
    const [newDevice, setNewDevice] = useState({
        mac: "",
        ip: "",
        userId: null as number | null,
    });
    const [newResource, setNewResource] = useState({
        name: "",
        type: "Host" as ResourceType,
        address: "",
        protocol: "",
        port: "",
        description: "",
    });
    const [newPolicy, setNewPolicy] = useState({
        fromUserId: null as number | null,
        toResourceId: null as number | null,
        action: "allow",
        priority: 0,
    });
    const [deviceAssignment, setDeviceAssignment] = useState({
        deviceId: null as number | null,
        resourceId: null as number | null,
    });
    const [checkIPs, setCheckIPs] = useState({ fromIP: "", toIP: "" });
    const [checkResult, setCheckResult] = useState<string | null>(null);

    // Load data
    useEffect(() => {
        loadUsers();
        loadDevices();
        loadResources();
        loadPolicies();
    }, []);

    const loadUsers = async () => {
        try {
            const response = await fetch(`${API_BASE}/users`);
            const result: DataResult<User[]> = await response.json();
            if (result.isSuccess && result.data) {
                setUsers(result.data);
            }
        } catch (error) {
            console.error("Error loading users:", error);
        }
    };

    const loadDevices = async () => {
        try {
            const response = await fetch(`${API_BASE}/devices`);
            const result: DataResult<Device[]> = await response.json();
            if (result.isSuccess && result.data) {
                setDevices(result.data);
            }
        } catch (error) {
            console.error("Error loading devices:", error);
        }
    };

    const loadResources = async () => {
        try {
            const response = await fetch(`${API_BASE}/resources`);
            const result: DataResult<Resource[]> = await response.json();
            if (result.isSuccess && result.data) {
                setResources(result.data);
            }
        } catch (error) {
            console.error("Error loading resources:", error);
        }
    };

    const loadPolicies = async () => {
        try {
            const response = await fetch(`${API_BASE}/policies`);
            const result: DataResult<Policy[]> = await response.json();
            if (result.isSuccess && result.data) {
                setPolicies(result.data);
            }
        } catch (error) {
            console.error("Error loading policies:", error);
        }
    };

    const createUser = async () => {
        try {
            const response = await fetch(`${API_BASE}/users`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(newUser),
            });
            const result: Result = await response.json();
            if (result.isSuccess) {
                setUserModalOpen(false);
                setNewUser({ name: "", role: "" });
                loadUsers();
            }
        } catch (error) {
            console.error("Error creating user:", error);
        }
    };

    const createDevice = async () => {
        try {
            const response = await fetch(`${API_BASE}/devices`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(newDevice),
            });
            const result: Result = await response.json();
            if (result.isSuccess) {
                setDeviceModalOpen(false);
                setNewDevice({ mac: "", userId: null, ip: "" });
                loadDevices();
            }
        } catch (error) {
            console.error("Error creating device:", error);
        }
    };

    const createResource = async () => {
        try {
            const response = await fetch(`${API_BASE}/resources`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(newResource),
            });
            const result: Result = await response.json();
            if (result.isSuccess) {
                setResourceModalOpen(false);
                setNewResource({
                    name: "",
                    type: "Host",
                    address: "",
                    protocol: "",
                    port: "",
                    description: "",
                });
                loadResources();
            }
        } catch (error) {
            console.error("Error creating resource:", error);
        }
    };

    const createPolicy = async () => {
        try {
            const response = await fetch(`${API_BASE}/policies`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(newPolicy),
            });
            const result: Result = await response.json();
            if (result.isSuccess) {
                setPolicyModalOpen(false);
                setNewPolicy({
                    fromUserId: null,
                    toResourceId: null,
                    action: "allow",
                    priority: 0,
                });
                loadPolicies();
            }
        } catch (error) {
            console.error("Error creating policy:", error);
        }
    };

    const assignDeviceToResource = async () => {
        try {
            const response = await fetch(`${API_BASE}/devices/resource`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(deviceAssignment),
            });
            const result: Result = await response.json();
            if (result.isSuccess) {
                setAssignDeviceModalOpen(false);
                setDeviceAssignment({ deviceId: null, resourceId: null });
                loadDevices();
            }
        } catch (error) {
            console.error("Error assigning device:", error);
        }
    };

    const checkPolicy = async () => {
        try {
            const response = await fetch(
                `${API_BASE}/policies/check?fromMac=${checkIPs.fromIP}&toMac=${checkIPs.toIP}`
            );
            const result: DataResult<{ action: string }> =
                await response.json();
            if (result.isSuccess && result.data) {
                setCheckResult(result.data.action);
            }
        } catch (error) {
            console.error("Error checking policy:", error);
        }
    };

    return (
        <>
            <Container size="xl" py="xl">
                <Group justify="space-between">
                    <Title order={1} mb="xl">
                        SDN Auth Server Manager
                    </Title>
                    <Button
                        variant="outline"
                        leftSection={<IconAlertCircle size={16} />}
                        onClick={() => setCheckModalOpen(true)}
                    >
                        Check Policy
                    </Button>
                </Group>
                <Tabs
                    value={activeTab}
                    onChange={(val) => setActiveTab(val || "users")}
                >
                    <Tabs.List>
                        <Tabs.Tab
                            value="users"
                            leftSection={<IconUsers size={16} />}
                        >
                            Users
                        </Tabs.Tab>
                        <Tabs.Tab
                            value="devices"
                            leftSection={<IconDevices size={16} />}
                        >
                            Devices
                        </Tabs.Tab>
                        <Tabs.Tab
                            value="resources"
                            leftSection={<IconFolder size={16} />}
                        >
                            Resources
                        </Tabs.Tab>
                        <Tabs.Tab
                            value="policies"
                            leftSection={<IconShield size={16} />}
                        >
                            Policies
                        </Tabs.Tab>
                    </Tabs.List>

                    <Tabs.Panel value="users" pt="md">
                        <Users setUserModalOpen={setUserModalOpen} users={users} />
                    </Tabs.Panel>

                    <Tabs.Panel value="devices" pt="md">
                        <Devices
                            setAssignDeviceModalOpen={setAssignDeviceModalOpen}
                            setDeviceModalOpen={setDeviceModalOpen}
                            devices={devices}
                        />
                    </Tabs.Panel>

                    <Tabs.Panel value="resources" pt="md">
                        <Resources
                            resourceTypeLabels={resourceTypeLabels}
                            resources={resources}
                            setResourceModalOpen={setResourceModalOpen}
                        />
                    </Tabs.Panel>

                    <Tabs.Panel value="policies" pt="md">
                        <Policies
                            refreshPolicies={loadPolicies}
                            policies={policies}
                            resourceTypeLabels={resourceTypeLabels}
                            setPolicyModalOpen={setPolicyModalOpen}
                        />
                    </Tabs.Panel>
                </Tabs>

                {/* Create User Modal */}
                <Modal
                    opened={userModalOpen}
                    onClose={() => setUserModalOpen(false)}
                    title="Create New User"
                >
                    <Stack>
                        <TextInput
                            label="Name"
                            placeholder="John Doe"
                            value={newUser.name}
                            onChange={(e) =>
                                setNewUser({ ...newUser, name: e.target.value })
                            }
                        />
                        <TextInput
                            label="Role"
                            placeholder="admin, user, guest"
                            value={newUser.role}
                            onChange={(e) =>
                                setNewUser({ ...newUser, role: e.target.value })
                            }
                        />
                        <Button onClick={createUser}>Create User</Button>
                    </Stack>
                </Modal>

                {/* Create Device Modal */}
                <Modal
                    opened={deviceModalOpen}
                    onClose={() => setDeviceModalOpen(false)}
                    title="Create New Device"
                >
                    <Stack>
                        <TextInput
                            label="IP"
                            placeholder="192.168.0.1"
                            value={newDevice.ip}
                            onChange={(e) =>
                                setNewDevice({ ...newDevice, ip: e.target.value })
                            }
                        />
                        <TextInput
                            label="MAC"
                            placeholder="42:00:aa:00:00:09"
                            value={newDevice.mac}
                            onChange={(e) =>
                                setNewDevice({ ...newDevice, mac: e.target.value })
                            }
                        />
                        <Select
                            label="Owner (Optional)"
                            placeholder="Select user"
                            data={users.map((u) => ({
                                value: u.id.toString(),
                                label: u.name,
                            }))}
                            value={newDevice.userId?.toString()}
                            onChange={(val) =>
                                setNewDevice({
                                    ...newDevice,
                                    userId: val ? parseInt(val) : null,
                                })
                            }
                            clearable
                        />
                        <Button onClick={createDevice}>Create Device</Button>
                    </Stack>
                </Modal>

                {/* Create Resource Modal */}
                <Modal
                    opened={resourceModalOpen}
                    onClose={() => setResourceModalOpen(false)}
                    title="Create New Resource"
                >
                    <Stack>
                        <TextInput
                            label="Name"
                            placeholder="Production Database"
                            value={newResource.name}
                            onChange={(e) =>
                                setNewResource({
                                    ...newResource,
                                    name: e.target.value,
                                })
                            }
                        />
                        <Select
                            label="Type"
                            data={[
                                { value: "Host", label: "Host" },
                                { value: "Subnet", label: "Subnet" },
                                { value: "VLAN", label: "VLAN" },
                                { value: "Application", label: "Application" },
                            ]}
                            value={newResource.type}
                            onChange={(val) =>
                                setNewResource({
                                    ...newResource,
                                    type: (val || "Host") as ResourceType,
                                })
                            }
                        />
                        <TextInput
                            label="Address"
                            placeholder="192.168.1.100 or db.example.com"
                            value={newResource.address}
                            onChange={(e) =>
                                setNewResource({
                                    ...newResource,
                                    address: e.target.value,
                                })
                            }
                        />
                        <TextInput
                            label="Protocol"
                            placeholder="TCP, HTTP, HTTPS"
                            value={newResource.protocol}
                            onChange={(e) =>
                                setNewResource({
                                    ...newResource,
                                    protocol: e.target.value,
                                })
                            }
                        />
                        <TextInput
                            label="Port"
                            placeholder="3306, 80, 443"
                            value={newResource.port}
                            onChange={(e) =>
                                setNewResource({
                                    ...newResource,
                                    port: e.target.value,
                                })
                            }
                        />
                        <TextInput
                            label="Description"
                            placeholder="Main production database"
                            value={newResource.description}
                            onChange={(e) =>
                                setNewResource({
                                    ...newResource,
                                    description: e.target.value,
                                })
                            }
                        />
                        <Button onClick={createResource}>Create Resource</Button>
                    </Stack>
                </Modal>

                {/* Create Policy Modal */}
                <Modal
                    opened={policyModalOpen}
                    onClose={() => setPolicyModalOpen(false)}
                    title="Create New Policy"
                >
                    <Stack>
                        <Select
                            label="From User"
                            placeholder="Select user"
                            data={users.map((u) => ({
                                value: u.id.toString(),
                                label: `${u.name} (${u.role})`,
                            }))}
                            value={newPolicy.fromUserId?.toString()}
                            onChange={(val) =>
                                setNewPolicy({
                                    ...newPolicy,
                                    fromUserId: val ? parseInt(val) : null,
                                })
                            }
                            required
                        />
                        <Select
                            label="To Resource"
                            placeholder="Select resource"
                            data={resources.map((r) => ({
                                value: r.id.toString(),
                                label: `${r.name} - ${r.address}`,
                            }))}
                            value={newPolicy.toResourceId?.toString()}
                            onChange={(val) =>
                                setNewPolicy({
                                    ...newPolicy,
                                    toResourceId: val ? parseInt(val) : null,
                                })
                            }
                            required
                        />
                        <Select
                            label="Action"
                            data={[
                                { value: "allow", label: "Allow" },
                                { value: "deny", label: "Deny" },
                            ]}
                            value={newPolicy.action}
                            onChange={(val) =>
                                setNewPolicy({
                                    ...newPolicy,
                                    action: val || "allow",
                                })
                            }
                        />
                        <NumberInput
                            label="Priority"
                            value={newPolicy.priority}
                            onChange={(val) =>
                                setNewPolicy({
                                    ...newPolicy,
                                    priority: val as number,
                                })
                            }
                        />
                        <Button onClick={createPolicy}>Create Policy</Button>
                    </Stack>
                </Modal>

                {/* Assign Device to Resource Modal */}
                <Modal
                    opened={assignDeviceModalOpen}
                    onClose={() => setAssignDeviceModalOpen(false)}
                    title="Assign Device to Resource"
                >
                    <Stack>
                        <Select
                            label="Device"
                            placeholder="Select device"
                            data={devices.map((d) => ({
                                value: d.id.toString(),
                                label: `${d.mac} (${d.user?.name || "Unassigned"})`,
                            }))}
                            value={deviceAssignment.deviceId?.toString()}
                            onChange={(val) =>
                                setDeviceAssignment({
                                    ...deviceAssignment,
                                    deviceId: val ? parseInt(val) : null,
                                })
                            }
                            required
                        />
                        <Select
                            label="Resource"
                            placeholder="Select resource"
                            data={resources.map((r) => ({
                                value: r.id.toString(),
                                label: `${r.name} - ${r.address}`,
                            }))}
                            value={deviceAssignment.resourceId?.toString()}
                            onChange={(val) =>
                                setDeviceAssignment({
                                    ...deviceAssignment,
                                    resourceId: val ? parseInt(val) : null,
                                })
                            }
                            required
                        />
                        <Button onClick={assignDeviceToResource}>Assign</Button>
                    </Stack>
                </Modal>

                {/* Check Policy Modal */}
                <Modal
                    opened={checkModalOpen}
                    onClose={() => {
                        setCheckModalOpen(false);
                        setCheckResult(null);
                    }}
                    title="Check Policy"
                >
                    <Stack>
                        <TextInput
                            label="From MAC"
                            value={checkIPs.fromIP}
                            onChange={(e) =>
                                setCheckIPs({ ...checkIPs, fromIP: e.target.value })
                            }
                        />
                        <TextInput
                            label="To MAC"
                            value={checkIPs.toIP}
                            onChange={(e) =>
                                setCheckIPs({ ...checkIPs, toIP: e.target.value })
                            }
                        />
                        <Button onClick={checkPolicy}>Check</Button>

                        {checkResult && (
                            <Alert
                                color={checkResult === "allow" ? "green" : "red"}
                                title="Policy Result"
                            >
                                Action: <strong>{checkResult.toUpperCase()}</strong>
                            </Alert>
                        )}
                    </Stack>
                </Modal>
            </Container>
        </>
    );
}

export default App;