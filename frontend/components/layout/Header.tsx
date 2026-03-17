export default function Header({ title }: { title: string }) {
  return (
    <header className="h-14 bg-gray-800 border-b border-gray-700 flex items-center px-6">
      <h2 className="text-white font-semibold text-base">{title}</h2>
    </header>
  );
}
