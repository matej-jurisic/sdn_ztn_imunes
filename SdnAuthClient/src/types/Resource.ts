export type ResourceType = "Host" | "Subnet" | "VLAN" | "Application";

export interface Resource {
    id: number;
    name: string;
    type: ResourceType;
    address: string;
    protocol?: string;
    port?: string;
    description?: string;
}
