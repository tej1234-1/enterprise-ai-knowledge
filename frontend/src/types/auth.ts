
export interface User {
  id: number;
  organization_id: number;
  name: string;
  email: string;
  role: "admin" | "member";
  is_active: boolean;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  organization_name: string;
  organization_slug: string;
  name: string;
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface RegisterResponse {
  message: string;
  user: User;
}
