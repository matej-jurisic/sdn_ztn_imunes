import { Badge, Button, Group, Table, Title } from "@mantine/core";
import { IconPlus } from "@tabler/icons-react";
import type { Dispatch, SetStateAction } from "react";
import type { User } from "../types/User";

interface Props {
    setUserModalOpen: Dispatch<SetStateAction<boolean>>;
    users: User[];
}

export default function Users({ setUserModalOpen, users }: Props) {
    return (
        <>
            <Group justify="space-between" mb="md">
                <Title order={2}>Users</Title>
                <Button
                    leftSection={<IconPlus size={16} />}
                    onClick={() => setUserModalOpen(true)}
                >
                    Add User
                </Button>
            </Group>

            <Table>
                <Table.Thead>
                    <Table.Tr>
                        <Table.Th>ID</Table.Th>
                        <Table.Th>Name</Table.Th>
                        <Table.Th>Role</Table.Th>
                    </Table.Tr>
                </Table.Thead>
                <Table.Tbody>
                    {users.map((user) => (
                        <Table.Tr key={user.id}>
                            <Table.Td>{user.id}</Table.Td>
                            <Table.Td>{user.name}</Table.Td>
                            <Table.Td>
                                <Badge>{user.role}</Badge>
                            </Table.Td>
                        </Table.Tr>
                    ))}
                </Table.Tbody>
            </Table>
        </>
    );
}
