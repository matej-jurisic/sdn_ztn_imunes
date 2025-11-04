import { Badge, Button, Card, Group, Modal, NumberInput, Select, Stack, Text, Title } from "@mantine/core";
import { IconPlus } from "@tabler/icons-react";
import { useState, type Dispatch, type SetStateAction } from "react";
import type { Policy } from "../types/Policy";
import type { ResourceType } from "../types/Resource";
import { API_BASE } from "../App";
import type { Result } from "../types/Result";

interface Props {
    setPolicyModalOpen: Dispatch<SetStateAction<boolean>>;
    policies: Policy[];
    resourceTypeLabels: Record<ResourceType, string>;
    refreshPolicies: () => void;
}

interface UpdatePolicy {
    action?: string;
    priority?: number;
}

export default function Policies({
    setPolicyModalOpen,
    policies,
    resourceTypeLabels,
    refreshPolicies
}: Props) {
    const [selectedPolicy, setSelectedPolicy] = useState<Policy>();

    const updatePolicy = async () => {
        try {
            if (!selectedPolicy) return;
            const request: UpdatePolicy = {
                action: selectedPolicy.action,
                priority: selectedPolicy.priority
            }
            const response = await fetch(`${API_BASE}/policies/${selectedPolicy.id}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(request),
            });
            const result: Result = await response.json();
            if (result.isSuccess) {
                setSelectedPolicy(undefined);
                refreshPolicies();
            }
        } catch (error) {
            console.error("Error creating device:", error);
        }
    }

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
                    <Card onClick={() => setSelectedPolicy(policy)} key={policy.id} shadow="sm" padding="md" withBorder>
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
            {/* Update Policy Modal*/}
            {selectedPolicy && (

                <Modal
                    opened={selectedPolicy !== undefined}
                    onClose={() => setSelectedPolicy(undefined)}
                    title="Update Policy"
                >
                    <Stack>
                        <Select
                            label="Action"
                            data={[
                                { value: "allow", label: "Allow" },
                                { value: "deny", label: "Deny" },
                            ]}
                            value={selectedPolicy.action}
                            onChange={(val) =>
                                setSelectedPolicy({
                                    ...selectedPolicy,
                                    action: val || "allow",
                                })
                            }
                        />
                        <NumberInput
                            label="Priority"
                            value={selectedPolicy.priority}
                            onChange={(val) =>
                                setSelectedPolicy({
                                    ...selectedPolicy,
                                    priority: val as number,
                                })
                            }
                        />
                        <Button onClick={updatePolicy}>Create Policy</Button>
                    </Stack>
                </Modal>
            )}
        </>
    );
}
