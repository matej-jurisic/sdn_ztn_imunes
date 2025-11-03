import { Badge, Button, Card, Group, Stack, Text, Title } from "@mantine/core";
import { IconPlus } from "@tabler/icons-react";
import type { Dispatch, SetStateAction } from "react";
import type { Policy } from "../types/Policy";
import type { ResourceType } from "../types/Resource";

interface Props {
    setPolicyModalOpen: Dispatch<SetStateAction<boolean>>;
    policies: Policy[];
    resourceTypeLabels: Record<ResourceType, string>;
}

export default function Policies({
    setPolicyModalOpen,
    policies,
    resourceTypeLabels,
}: Props) {
    return (
        <>
            <Group justify="space-between" mb="md">
                <Title order={2}>Policies</Title>
                <Button
                    leftSection={<IconPlus size={16} />}
                    onClick={() => setPolicyModalOpen(true)}
                >
                    Add Policy
                </Button>
            </Group>

            <Stack gap="md">
                {policies.map((policy) => (
                    <Card key={policy.id} shadow="sm" padding="md" withBorder>
                        <Group justify="space-between" mb="xs">
                            <Text fw={500}>Policy #{policy.id}</Text>
                            <Badge
                                color={
                                    policy.action === "allow" ? "green" : "red"
                                }
                            >
                                {policy.action?.toUpperCase()}
                            </Badge>
                        </Group>
                        <Group gap="xs" mb="xs">
                            <Text size="sm">
                                <strong>From:</strong> {policy.fromUser.name} (
                                {policy.fromUser.role})
                            </Text>
                            <Text size="sm">→</Text>
                            <Text size="sm">
                                <strong>To:</strong> {policy.toResource.name}
                            </Text>
                        </Group>
                        <Group gap="md">
                            <Badge variant="light">
                                {resourceTypeLabels[policy.toResource.type]}
                            </Badge>
                            {policy.toResource.address && (
                                <Badge variant="light">
                                    {policy.toResource.address}
                                </Badge>
                            )}
                            <Badge variant="light">
                                Priority: {policy.priority}
                            </Badge>
                        </Group>
                    </Card>
                ))}
            </Stack>
        </>
    );
}
