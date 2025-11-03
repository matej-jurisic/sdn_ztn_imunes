export interface Result {
    messages?: string[];
    statusCode: string;
    isSuccess: boolean;
    isFailure: boolean;
}

export interface DataResult<T> extends Result {
    data: T;
}
