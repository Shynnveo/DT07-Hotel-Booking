package com.hotelcore.web;

import com.hotelcore.dto.BookingDto;
import com.hotelcore.dto.CancelRequest;
import com.hotelcore.dto.CreateBookingRequest;
import com.hotelcore.dto.PayRequest;
import com.hotelcore.security.Session;
import com.hotelcore.service.BookingService;
import com.hotelcore.service.QueryService;
import jakarta.validation.Valid;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestAttribute;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class BookingController {

    private final BookingService bookingService;
    private final QueryService queryService;

    public BookingController(BookingService bookingService, QueryService queryService) {
        this.bookingService = bookingService;
        this.queryService = queryService;
    }

    // ---- khách hàng (và nhân viên đặt hộ) ----
    @PostMapping("/bookings")
    public ResponseEntity<BookingDto> create(@RequestAttribute("session") Session session,
                                             @Valid @RequestBody CreateBookingRequest request) {
        return ResponseEntity.status(HttpStatus.CREATED).body(bookingService.create(session, request));
    }

    @GetMapping("/bookings/mine")
    public List<BookingDto> mine(@RequestAttribute("session") Session session) {
        return queryService.bookings(session.customerId(), null, 200);
    }

    @PostMapping("/bookings/{id}/cancel")
    public BookingDto cancel(@RequestAttribute("session") Session session, @PathVariable Long id,
                             @RequestBody(required = false) CancelRequest request) {
        return bookingService.cancel(session, id, request == null ? null : request.reason());
    }

    // ---- quản trị: danh sách và đổi trạng thái ----
    /** Phiếu đặt mới nhất (tối đa limit, mặc định 100); q tìm theo mã phiếu hoặc tên khách. */
    @GetMapping("/admin/bookings")
    public List<BookingDto> all(@RequestParam(required = false) String q,
                                @RequestParam(defaultValue = "100") int limit) {
        return queryService.bookings(null, q, limit);
    }

    @PostMapping("/admin/bookings/{id}/confirm")
    public BookingDto confirm(@RequestAttribute("session") Session session, @PathVariable Long id) {
        return bookingService.confirm(session, id);
    }

    @PostMapping("/admin/bookings/{id}/check-in")
    public BookingDto checkIn(@RequestAttribute("session") Session session, @PathVariable Long id) {
        return bookingService.checkIn(session, id);
    }

    @PostMapping("/admin/bookings/{id}/check-out")
    public BookingDto checkOut(@RequestAttribute("session") Session session, @PathVariable Long id) {
        return bookingService.checkOut(session, id);
    }

    @PostMapping("/admin/bookings/{id}/pay")
    public BookingDto pay(@RequestAttribute("session") Session session, @PathVariable Long id,
                          @RequestBody(required = false) PayRequest request) {
        return bookingService.pay(session, id, request == null ? null : request.amount(),
                request == null ? null : request.method());
    }
}
