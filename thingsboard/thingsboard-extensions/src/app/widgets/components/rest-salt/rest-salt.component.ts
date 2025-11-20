///
/// Copyright © 2023 ThingsBoard, Inc.
///

import { Component, Input, OnInit, ViewEncapsulation } from '@angular/core';

@Component({
  selector: 'rest-salt',
  templateUrl: './rest-salt.component.html',
  styleUrls: [
    './rest-salt.component.scss'
  ],
  encapsulation: ViewEncapsulation.None
})
export class RestSaltComponent implements OnInit {
  @Input() a: any;
  
  constructor() {}

  ngOnInit(): void {

  }
}
