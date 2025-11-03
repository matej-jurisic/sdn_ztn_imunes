import { Badge, Button, Card, Group, Stack, Text, Title } from "@mantine/core";
import { IconPlus } from "@tabler/icons-react";
import type { Dispatch, SetStateAction } from "react";
import type { Resource, ResourceType } from "../types/Resource";

interface Props {
    setResourceModalOpen: Dispatch<SetStateAction<boolean>>;
    resources: Resource[];
    resourceTypeLabels: Record<ResourceType, string>;
}

export default function Resources({
    setResourceModalOpen,
    resources,
    resourceTypeLabels,
}: Props) {
    return (
        <>
            <Group justify="space-between" mb="md">
                <Title order={2}>Resources</Title>
                <Button
                    leftSection={<IconPlus size={16} />}
                    onClick={() => setResourceModalOpen(true)}
                >
                    Add Resource
                </Button>
            </Group>

            <Stack gap="md">
                {resources.map((resource) => (
                    <Card key={resource.id} shadow="sm" padding="md" withBorder>
                        <Group justify="space-between" mb="xs">
                            <Text fw={500}>{resource.name}</Text>
                            <Badge color="blue">
                                {resourceTypeLabels[resource.type]}
                            </Badge>
                        </Group>
                        <Text size="sm" c="dimmed" mb="xs">
                            {resource.description || "No description"}
                        </Text>
                        <Group gap="md">
                            <Text size="sm">
                                <strong>Address:</strong> {resource.address}
                            </Text>
                            {resource.protocol && (
                                <Badge variant="light">
                                    {resource.protocol}
                                </Badge>
                            )}
                            {resource.port && (
                                <Badge variant="light">
                                    Port: {resource.port}
                                </Badge>
                            )}
                        </Group>
                    </Card>
                ))}
            </Stack>
        </>
    );
}
