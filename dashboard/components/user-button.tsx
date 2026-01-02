"use client";

import { UserButton as ClerkUserButton } from "@clerk/nextjs";

export function UserButton() {
  return (
    <ClerkUserButton
      afterSignOutUrl="/sign-in"
      appearance={{
        elements: {
          avatarBox: "w-10 h-10 border-2 border-purple-500/20 hover:border-purple-500/40 transition-all",
          userButtonPopoverCard: "glass shadow-2xl",
          userButtonPopoverActionButton: "hover:bg-gray-800/50",
        },
      }}
      userProfileProps={{
        appearance: {
          elements: {
            card: "glass shadow-2xl",
            navbar: "glass",
            pageScrollBox: "glass",
          },
        },
      }}
    />
  );
}