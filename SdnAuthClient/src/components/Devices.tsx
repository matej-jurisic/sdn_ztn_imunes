import { Badge, Button, Group, Table, Text, Title } from "@mantine/core";
import { IconPlus } from "@tabler/icons-react";
import type { Dispatch, SetStateAction } from "react";
import type { Device } from "../types/Device";

interface Props {
    setAssignDeviceModalOpen: Dispatch<SetStateAction<boolean>>;
    setDeviceModalOpen: Dispatch<SetStateAction<boolean>>;
    devices: Device[];
}

export default function Devices({
    setAssignDeviceModalOpen,
    setDeviceModalOpen,
    devices,
}: Props) {
    return (
        <>
            <Group justify="space-between" mb="md">
                <Title order={2}>Devices</Title>
                <Group>
                    <Button
                        variant="outline"
                        onClick={() => setAssignDeviceModalOpen(true)}
                    >
                        Assign to Resource
                    </Button>
                    <Button
                        leftSection={<IconPlus size={16} />}
                        onClick={() => setDeviceModalOpen(true)}
                    >
                        Add Device
                    </Button>
                </Group>
            </Group>

            <Table>
                <Table.Thead>
                    <Table.Tr>
                        <Table.Th>ID</Table.Th>
                        <Table.Th>MAC</Table.Th>
                        <Table.Th>IP Address</Table.Th>
                        <Table.Th>Owner</Table.Th>
                        <Table.Th>Resources</Table.Th>
                    </Table.Tr>
                </Table.Thead>
                <Table.Tbody>
                    {devices.map((device) => (
                        <Table.Tr key={device.id}>
                            <Table.Td>{device.id}</Table.Td>
                            <Table.Td>{device.mac}</Table.Td>
                            <Table.Td>{device.ip}</Table.Td>
                            <Table.Td>
                                {device.user?.name || "Unassigned"}
                            </Table.Td>
                            <Table.Td>
                                {device.resources &&
                                    device.resources.length > 0 ? (
                                    <Group gap="xs">
                                        {device.resources.map((r) => (
                                            <Badge key={r.id} size="sm">
                                                {r.name}
                                            </Badge>
                                        ))}
                                    </Group>
                                ) : (
                                    <Text size="sm" c="dimmed">
                                        None
                                    </Text>
                                )}
                            </Table.Td>
                        </Table.Tr>
                    ))}
                </Table.Tbody>
            </Table>
        </>
    );
}
