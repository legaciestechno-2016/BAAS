import { SignUp } from "@clerk/nextjs";

export default function SignUpPage() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-purple-900 via-gray-900 to-pink-900">
      <div className="absolute inset-0 bg-[url('/grid.svg')] bg-center [mask-image:linear-gradient(180deg,white,rgba(255,255,255,0))]" />
      
      <div className="relative z-10 w-full max-w-md px-6">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">
            Join LyntX Today
          </h1>
          <p className="text-gray-400">
            Start building AI-powered backends in minutes
          </p>
        </div>
        
        <SignUp
          routing="path"
          path="/sign-up"
          signInUrl="/sign-in"
          afterSignUpUrl="/"
          appearance={{
            elements: {
              rootBox: "w-full",
              card: "glass shadow-2xl",
            },
          }}
        />
        
        <div className="mt-8 text-center">
          <div className="mb-4 p-4 bg-purple-900/20 border border-purple-500/20 rounded-xl">
            <p className="text-sm text-purple-300">
              🚀 <strong>Launch Special:</strong> Get 3 months free on Pro tier
            </p>
          </div>
          
          <p className="text-sm text-gray-400">
            By signing up, you agree to our{" "}
            <a href="#" className="text-purple-400 hover:text-purple-300">
              Terms of Service
            </a>{" "}
            and{" "}
            <a href="#" className="text-purple-400 hover:text-purple-300">
              Privacy Policy
            </a>
          </p>
        </div>
      </div>
    </div>
  );
}