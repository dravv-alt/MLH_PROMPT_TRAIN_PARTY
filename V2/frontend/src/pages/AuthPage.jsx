import { Show, UserButton } from "@clerk/react";
import AuthEntryButton from "../components/AuthEntryButton";

export default function AuthPage() {
  return (
    <section className="page-panel auth-panel">
      <h1>Access your private space</h1>
      <p className="muted">
        Google sign-in is enabled for this build. Your identity is never sent to the reflection model payload.
      </p>

      <Show when="signed-out">
        <div className="hero-actions">
          <AuthEntryButton className="primary-btn" />
        </div>
      </Show>

      <Show when="signed-in">
        <div className="card" style={{ marginTop: "14px" }}>
          <p className="muted">You are signed in.</p>
          <UserButton />
        </div>
      </Show>
    </section>
  );
}
