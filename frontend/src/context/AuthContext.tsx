
"use client";

import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";

import {
  apiFetch,
  getToken,
  saveToken,
  removeToken,
} from "@/lib/api";

import type {
  User,
  LoginRequest,
  RegisterRequest,
  RegisterResponse,
  TokenResponse,
} from "@/types/auth";

interface AuthContextType {
  user: User | null;
  loading: boolean;
  isAuthenticated: boolean;
  login: (data: LoginRequest) => Promise<void>;
  register: (data: RegisterRequest) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(
  undefined
);

export function AuthProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    async function initializeAuth() {
      try {
        const token = getToken();

        if (!token) {
          return;
        }

        const currentUser = await apiFetch<User>("/auth/me");

        if (active) {
          setUser(currentUser);
        }
      } catch {
        removeToken();

        if (active) {
          setUser(null);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    function handleUnauthorized() {
      setUser(null);
    }

    window.addEventListener(
      "knowledge-ai:unauthorized",
      handleUnauthorized
    );

    void initializeAuth();

    return () => {
      active = false;

      window.removeEventListener(
        "knowledge-ai:unauthorized",
        handleUnauthorized
      );
    };
  }, []);

  async function login(data: LoginRequest) {
    const response = await apiFetch<TokenResponse>(
      "/auth/login",
      {
        method: "POST",
        body: JSON.stringify(data),
      },
      false
    );

    saveToken(response.access_token);

    try {
      const currentUser = await apiFetch<User>("/auth/me");
      setUser(currentUser);
    } catch (error) {
      removeToken();
      setUser(null);
      throw error;
    }
  }

  async function register(data: RegisterRequest) {
    await apiFetch<RegisterResponse>(
      "/auth/register",
      {
        method: "POST",
        body: JSON.stringify(data),
      },
      false
    );
  }

  function logout() {
    removeToken();
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: user !== null,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error(
      "useAuth must be used inside AuthProvider"
    );
  }

  return context;
}
