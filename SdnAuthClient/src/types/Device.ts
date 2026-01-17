import type { Resource } from "./Resource";
import type { User } from "./User";

export interface Device {
    id: number;
    ip?: string;
    mac: string;
    user?: User;
    resources?: Resource[];
}
