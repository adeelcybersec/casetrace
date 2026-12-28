import { Link } from "react-router";
import { PageHeader } from "../components/Parts";

export function NotFoundPage() {
  return (
    <PageHeader title="This page does not exist">
      It may have moved, or you may not have access. <Link to="/tasks">Go to your tasks</Link>
    </PageHeader>
  );
}
