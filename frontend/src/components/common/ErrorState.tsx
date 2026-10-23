export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="p-4 text-sm bg-red-50 border border-red-200 rounded-lg text-red-700">
      <p>{message}</p>
      {onRetry && (
        <button onClick={onRetry} className="mt-2 text-xs font-medium text-red-600 hover:underline">
          Retry
        </button>
      )}
    </div>
  );
}
