// Purpose: load dashboard data while keeping request state separate from UI choices.
// React: useState stores related values together; useEffect runs and cancels requests.
import { useEffect, useState } from "react";
// Local client owns HTTP requests; local types describe the API responses.
import { getInvestigation, listOpenLines } from "../api/orders";
import type { OrderLineListResponse, InvestigationResponse } from "../types/orders";

interface ListState {
  page: OrderLineListResponse | null;
  loading: boolean;
  error: string | null;
}
interface DetailState {
  line: InvestigationResponse | null;
  loading: boolean;
  error: string | null;
}

const pageSize = 5;
const emptyDetail: DetailState = { line: null, loading: false, error: null };

export function useOrdersDashboard() {
  // Each API request updates its data/loading/error together.
  const [list, setList] = useState<ListState>({ page: null, loading: true, error: null });
  const [detail, setDetail] = useState<DetailState>(emptyDetail);
  // Selection and paging are local UI choices, separate from the returned API data.
  const [selected, setSelected] = useState<InvestigationResponse | null>(null);
  const [query, setQuery] = useState({ offset: 0, refresh: 0 });

  // * Load the current page of order lines for the table.
  useEffect(() => {
    const controller = new AbortController();
    setList({ page: null, loading: true, error: null });
    // * Added in 03.01: request a page, then save the complete list request state.
    listOpenLines(pageSize, query.offset, controller.signal)
      .then((page) => {
        if (!controller.signal.aborted) setList({ page, loading: false, error: null });
      })
      .catch((error: unknown) => {
        if (!controller.signal.aborted) setList({ page: null, loading: false, error: error instanceof Error ? error.message : "Cannot load the list." });
      });
    return () => controller.abort();
  }, [query]);

  // * Load the stock evidence when the user selects an order line.
  useEffect(() => {
    if (!selected) return;
    const controller = new AbortController();
    setDetail({ line: null, loading: true, error: null });
    // * Added in 03.01: selection reuses the existing single-line endpoint.
    getInvestigation(selected.order_id, selected.line_no, controller.signal)
      .then((line) => {
        if (!controller.signal.aborted) setDetail({ line, loading: false, error: null });
      })
      .catch((error: unknown) => {
        if (!controller.signal.aborted) setDetail({ line: null, loading: false, error: error instanceof Error ? error.message : "Cannot load this line." });
      });
    return () => controller.abort();
  }, [selected]);

  function clearSelection() {
    setSelected(null);
    setDetail(emptyDetail);
  }
  function changePage(offset: number) {
    clearSelection();
    setQuery((current) => ({ ...current, offset }));
  }
  function refresh() {
    clearSelection();
    setQuery((current) => ({ offset: 0, refresh: current.refresh + 1 }));
  }

  return {
    page: list.page, loading: list.loading, error: list.error,
    detail: detail.line, detailLoading: detail.loading, detailError: detail.error,
    selected, offset: query.offset, pageSize, select: setSelected, refresh,
    previous: () => changePage(Math.max(0, query.offset - pageSize)),
    next: () => changePage(query.offset + pageSize),
  };
}
